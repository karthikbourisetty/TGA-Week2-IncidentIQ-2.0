"""Run bounded agent turns and validate citations against observed tool output."""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from threading import BoundedSemaphore, Lock
from time import monotonic

from langchain.agents import create_agent
from langchain.agents.middleware import wrap_model_call, wrap_tool_call
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.errors import GraphRecursionError
from langsmith import tracing_context
from pydantic import ValidationError

from agent.prompts import SYSTEM_PROMPT
from agent.tools import build_tools
from config import FeatureError, Unavailable, integer, required, value

CITATION = re.compile(r"\[[ \t]*`?([A-Z][A-Z0-9-]{1,63})`?[ \t]*\](?:\(#[^()\n]*\))?")
PATH_EDGE = r"\s*(?:-\[:DEPENDS_ON\]->|→|->)\s*"
ENTITY_ID = r"(?:APP|CMP)-[A-Z0-9-]+"
PATH = re.compile(rf"\b{ENTITY_ID}(?:{PATH_EDGE}{ENTITY_ID})+")
TROUBLESHOOTING_REQUEST = re.compile(r"\b(?:troubleshoot|diagnose)\b", re.IGNORECASE)
SAFE_ENUMS = {
    "direction": {"upstream", "downstream", "both"},
    "document_type": {"incident", "rca", "runbook", "policy"},
    "severity": {"P1", "P2", "P3", "P4"},
}
SAFE_NUMBERS = {"depth", "start_epoch", "end_epoch"}
SAFE_IDS = {
    "application_id": r"APP-[A-Z]{2,8}", "root_cause_id": r"RC-[A-Z-]{3,32}",
    "incident_id": r"INC-[0-9]{1,8}",
    "document_id": r"(?:RCA-)?INC-[0-9]{1,8}|RB-[A-Z]{2,8}-[0-9]{3}|POL-[A-Z-]{2,24}",
}
WORKERS = ThreadPoolExecutor(max_workers=4, thread_name_prefix="incidentiq")
SLOTS = BoundedSemaphore(4)


@dataclass
class Response:
    text: str
    sources: dict = field(default_factory=dict)
    trace: list = field(default_factory=list)
    cited_ids: list = field(default_factory=list)
    verified: bool = True


def is_valid_path(candidate, evidence):
    claimed = re.split(PATH_EDGE, candidate)
    for records in evidence.values():
        for record in records:
            path = record.get("path")
            if path:
                steps = path.split(" -[:DEPENDS_ON]-> ")
                if any(steps[i:i + len(claimed)] == claimed for i in range(len(steps))):
                    return True
    return False


def validate_answer(text, sources):
    cited = list(dict.fromkeys(CITATION.findall(text)))
    paths = PATH.findall(text)
    if any(source not in sources for source in cited) or any(
        not is_valid_path(path, sources) for path in paths
    ):
        return "The generated answer contained an unverified reference. Review the retrieved evidence below or ask a narrower question.", [], False

    text = CITATION.sub(r"[\1]", text)
    path_sources = []
    for path in paths:
        ids = re.split(PATH_EDGE, path)
        text = text.replace(path, " -[:DEPENDS_ON]-> ".join(ids))
        if ids[0] not in cited and ids[0] not in path_sources:
            path_sources.append(ids[0])
    if path_sources:
        text += "\n\nDependency evidence: " + ", ".join(f"[{key}]" for key in path_sources)
        cited.extend(path_sources)
    if sources and not cited:
        return "The generated answer did not cite the retrieved evidence. Review the evidence below or ask a narrower question.", [], False
    return text, cited, True


def merge_sources(target, sources):
    for key, cards in sources.items():
        stored = target.setdefault(key, [])
        for card in cards:
            if card not in stored:
                stored.append(card)


def safe_arguments(arguments):
    safe = {}
    for key, item in arguments.items():
        if type(item) is int and key in SAFE_NUMBERS:
            safe[key] = item
        elif isinstance(item, str) and (item in SAFE_ENUMS.get(key, ()) or
                                        key in SAFE_IDS and re.fullmatch(SAFE_IDS[key], item)):
            safe[key] = item
        else:
            safe[key] = "[redacted]"
    return safe


class AgentRun:
    def __init__(self, max_calls, deadline, *, search_first=False):
        self.max_calls = max_calls
        self.search_first = search_first
        self.deadline = deadline
        self.trace = []
        self.sources = {}
        self.seen = set()
        self.lock = Lock()

    def middleware(self):
        @wrap_model_call
        def bound_model(request, handler):
            if monotonic() >= self.deadline:
                raise TimeoutError
            with self.lock:
                exhausted = len(self.trace) >= self.max_calls
                require_search = self.search_first and not self.trace
            if exhausted:
                request = request.override(tools=[], tool_choice=None)
            elif require_search:
                request = request.override(tool_choice="search_knowledge_base")
            return handler(request)

        @wrap_tool_call
        def observe_tool(request, handler):
            started = monotonic()
            call = request.tool_call
            name, arguments = call["name"], call["args"]
            signature = (name, json.dumps(arguments, sort_keys=True).casefold())
            with self.lock:
                if started >= self.deadline:
                    raise TimeoutError
                if len(self.trace) >= self.max_calls:
                    return ToolMessage("Tool call limit reached. Answer using available evidence.", tool_call_id=call["id"])
                entry = {
                    "order": len(self.trace) + 1, "tool": name, "arguments": safe_arguments(arguments),
                    "status": "running", "source_ids": [], "retrieved": 0, "started": started,
                }
                self.trace.append(entry)
                duplicate = signature in self.seen
                self.seen.add(signature)

            sources, count, error = {}, 0, ""
            try:
                if duplicate:
                    raise FeatureError("Duplicate call skipped. Use the previous result or change the arguments.")
                message = handler(request)
                if not isinstance(message, ToolMessage) or not message.artifact:
                    raise FeatureError("The tool returned no usable result. Check its arguments.")
                sources, count = message.artifact
                status = "success" if sources else "empty"
            except ValidationError:
                status, error = "invalid", "Invalid arguments. Follow the tool input schema."
            except Unavailable as exc:
                status, error = "unavailable", str(exc)
            except FeatureError as exc:
                status, error = ("duplicate" if duplicate else "invalid"), str(exc)
            except Exception:
                status, error = "error", "The tool could not complete its request."
            if error:
                message = ToolMessage(
                    json.dumps({"status": status, "message": error}), tool_call_id=call["id"],
                    name=name, status="error",
                )
            with self.lock:
                merge_sources(self.sources, sources)
                entry.update(
                    status=status, duration_ms=round((monotonic() - started) * 1000),
                    source_ids=list(sources), retrieved=count, error=error,
                )
            return message

        return [bound_model, observe_tool]

    def snapshot(self):
        with self.lock:
            trace = []
            for entry in self.trace:
                row = dict(entry)
                started = row.pop("started")
                if row["status"] == "running":
                    row.update(status="timed out", duration_ms=round((monotonic() - started) * 1000),
                               error="The turn deadline elapsed.")
                trace.append(row)
            return {key: cards.copy() for key, cards in self.sources.items()}, trace


def openrouter_model(timeout):
    return ChatOpenAI(
        api_key=required("OPENROUTER_API_KEY"),
        base_url=value("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
        model=value("OPENROUTER_MODEL", "openai/gpt-4o-mini"),
        temperature=0, timeout=timeout, max_retries=0, max_tokens=2500,
    )


def invoke_agent(model, run, messages, previous):
    with tracing_context(enabled=False):
        agent = create_agent(model, build_tools(), system_prompt=SYSTEM_PROMPT, middleware=run.middleware())
        result = agent.invoke(
            {"messages": messages},
            config={"recursion_limit": run.max_calls * 2 + 6},
        )
        final = result["messages"][-1]
        if not isinstance(final, AIMessage) or final.tool_calls or not final.text:
            return None

        sources, trace = run.snapshot()
        if run.search_first and not any(step["tool"] == "search_knowledge_base" for step in trace):
            return "I couldn't search the knowledge base for this troubleshooting request.", [], False
        available = {}
        merge_sources(available, previous)
        merge_sources(available, sources)
        checked = validate_answer(final.text, available if sources or CITATION.search(final.text) else {})
        if checked[2] or not available or monotonic() >= run.deadline:
            return checked

        correction = HumanMessage(
            "Revise your last answer using the tool results already shown. For each synthetic claim, "
            "write an exact source ID in square brackets, for example [RCA-INC-164] when that ID is available. "
            "Use separate brackets, no Markdown links, and copy IDs without shortening them. "
            "Remove unsupported claims. Use only these verified IDs: " + ", ".join(available)
        )
        try:
            revision = model.invoke([SystemMessage(SYSTEM_PROMPT), *result["messages"], correction])
        except Exception:
            return checked
        if not isinstance(revision, AIMessage) or revision.tool_calls or not revision.text:
            return checked
        return validate_answer(revision.text, available)


def ask(question, history=()):
    question = question.strip()
    if not 1 <= len(question) <= 4000:
        return Response("Enter a question of 1 to 4,000 characters.", verified=False)
    try:
        timeout = integer("AGENT_TIMEOUT_SECONDS", 60, 1, 300)
        max_calls = integer("AGENT_MAX_TOOL_CALLS", 8, 1, 20)
        model = openrouter_model(timeout)
    except FeatureError as error:
        return Response(str(error), verified=False)
    except (ValueError, TypeError):
        return Response("Check the OpenRouter model and base URL settings.", verified=False)

    run = AgentRun(
        max_calls, monotonic() + timeout, search_first=bool(TROUBLESHOOTING_REQUEST.search(question)),
    )
    previous = {}
    messages = []
    for asked, response in history[-6:]:
        if response.verified:
            messages.extend([HumanMessage(asked), AIMessage(response.text)])
            merge_sources(previous, {key: response.sources[key] for key in response.cited_ids})
    messages.append(HumanMessage(question))

    if not SLOTS.acquire(blocking=False):
        return Response("The assistant is busy. Try again in a moment.", verified=False)
    job = WORKERS.submit(invoke_agent, model, run, messages, previous)
    job.add_done_callback(lambda _: SLOTS.release())
    try:
        result = job.result(timeout=max(0, run.deadline - monotonic()))
    except TimeoutError:
        sources, trace = run.snapshot()
        return Response("The assistant reached its time limit. Review the available evidence or ask a narrower question.",
                        sources, trace, verified=False)
    except GraphRecursionError:
        sources, trace = run.snapshot()
        return Response("The assistant reached its iteration limit. Review the evidence or ask a narrower question.",
                        sources, trace, verified=False)
    except Exception:
        sources, trace = run.snapshot()
        return Response("The assistant could not complete this turn. Check OpenRouter in Settings and review the tool trace.",
                        sources, trace, verified=False)

    sources, trace = run.snapshot()
    merge_sources(previous, sources)
    if result is None:
        return Response("The assistant reached its tool limit before writing an answer.", sources, trace, verified=False)
    text, cited, verified = result
    displayed = {**sources, **{key: previous[key] for key in cited}}
    return Response(text, displayed, trace, cited, verified)
