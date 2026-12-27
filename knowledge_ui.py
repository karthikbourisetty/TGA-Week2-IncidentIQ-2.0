"""Streamlit screens for the assistant, investigator, catalog, graph, and settings."""
import json

import streamlit as st
from openai import OpenAI, OpenAIError

from agent.sre_agent import ask
from config import FeatureError, required, value
from knowledge import neo4j_graph, pinecone_store
from knowledge.document_loader import load_documents, manifest
from knowledge.embeddings import dimension, model_name
from ui_components import empty_state, page_heading, source_excerpt

SUGGESTIONS = [
    ("Kafka broker saturation", "How do I troubleshoot Kafka broker saturation?", ":material/description:"),
    ("Oracle dependencies", "Which applications depend on Oracle?", ":material/account_tree:"),
    ("Escalation policy", "What is our incident escalation policy?", ":material/policy:"),
    ("Payment connection pools", "Have we seen payment connection pool issues before?", ":material/search:"),
]


def show_source_list(response):
    if not response.sources:
        st.caption("No knowledge-base sources were cited for this response.")
        return
    cited = response.cited_ids
    st.markdown("**Sources used**" if cited else "**Retrieved evidence**")
    for source_id in cited or response.sources:
        cards = response.sources[source_id]
        providers = ", ".join(dict.fromkeys(card["kind"] for card in cards))
        title = cards[0]["title"]
        with st.expander(f"{source_id} · {title} · {providers}", icon=":material/library_books:"):
            for card in cards:
                source_excerpt(card)


def show_response(response, *, list_sources=False):
    st.markdown(response.text)
    if list_sources:
        show_source_list(response)
    elif response.sources:
        ids = response.cited_ids or list(response.sources)
        with st.expander(f"Sources · {len(ids)}", icon=":material/library_books:"):
            for key in ids:
                st.markdown(f"**{key}**")
                for card in response.sources[key]:
                    source_excerpt(card)
    if response.trace:
        with st.expander(f"Tool activity · {len(response.trace)} steps", icon=":material/route:"):
            rows = [{
                "Step": step["order"], "Tool": step["tool"], "Status": step["status"].title(),
                "Time (ms)": step["duration_ms"], "Results": step["retrieved"],
            } for step in response.trace]
            st.dataframe(rows, hide_index=True, width="stretch")
            with st.expander("Arguments and returned IDs"):
                for step in response.trace:
                    st.markdown(f'**{step["order"]}. `{step["tool"]}`**')
                    st.json(step["arguments"], expanded=False)
                    if step["source_ids"]:
                        st.text(", ".join(step["source_ids"]))
                    if step["error"]:
                        st.caption(step["error"])
    elif list_sources:
        st.caption("Tool activity: no tools were called.")


def assistant():
    page_heading("Knowledge Assistant", "Ask about incidents, runbooks, dependencies, or recovery metrics.")
    if "knowledge_history" not in st.session_state:
        st.session_state.knowledge_history = []
    history = st.session_state.knowledge_history

    chosen = None
    if history:
        if st.button("New conversation", type="tertiary", icon=":material/add:"):
            history.clear()
            st.rerun()
    else:
        with st.container(key="iq-assistant-starters"):
            st.subheader("Try a question", anchor=False)
            for column, (label, question, icon) in zip(st.columns(2), SUGGESTIONS[:2]):
                if column.button(label, icon=icon, width="stretch"):
                    chosen = question
            for column, (label, question, icon) in zip(st.columns(2), SUGGESTIONS[2:]):
                if column.button(label, icon=icon, width="stretch"):
                    chosen = question

    for question, response in history:
        st.chat_message("user").text(question)
        with st.chat_message("assistant", avatar=":material/auto_awesome:"):
            show_response(response, list_sources=True)

    typed = st.chat_input("Ask IncidentIQ about the synthetic environment", max_chars=4000)
    question = typed or chosen
    if question:
        st.chat_message("user").text(question)
        with st.chat_message("assistant", avatar=":material/auto_awesome:"), st.spinner("Retrieving operational evidence…"):
            response = ask(question, history)
            history.append((question, response))
        st.rerun()


def report_markdown(question, response):
    sections = ["# IncidentIQ investigation", "Synthetic training environment.", "## Reported symptoms", question,
                "## Findings", response.text, "## Source evidence"]
    for key in response.cited_ids or response.sources:
        sections.append(f"### [{key}]")
        for card in response.sources[key]:
            sections.extend([f'{card["kind"]} · {card["title"]} · {card["source"]}', card["text"]])
    if response.trace:
        sections.append("## Agent Execution Trace")
        for step in response.trace:
            sections.append(f'{step["order"]}. `{step["tool"]}` · {step["status"]} · {step["retrieved"]} results')
    return "\n\n".join(sections)


def investigator():
    page_heading("Incident Investigator", "Gather historical evidence, map potential impact, and export an investigation report.")
    if st.button("Load Kafka example", icon=":material/science:", type="tertiary"):
        st.session_state.investigation_entity = "Kafka"
        st.session_state.investigation_symptoms = "Kafka consumer lag is increasing and Spark processing is delayed."
    with st.form("investigate"):
        st.subheader("Incident details", anchor=False)
        identity, priority = st.columns([3, 1])
        entity = identity.text_input(
            "Application or component", placeholder="e.g. Kafka", max_chars=120, key="investigation_entity",
        )
        severity = priority.selectbox("Severity", ["P1", "P2", "P3", "P4"], index=None, placeholder="Optional")
        symptoms = st.text_area(
            "Observed symptoms", placeholder="What changed? Include the symptoms and when they started.",
            max_chars=1200, key="investigation_symptoms",
        )
        observed, additional = st.columns(2)
        errors = observed.text_area("Error messages (optional)", max_chars=1000)
        context = additional.text_area("Additional context (optional)", max_chars=1000)
        submitted = st.form_submit_button("Investigate", type="primary", icon=":material/troubleshoot:")
    if submitted:
        if not symptoms.strip():
            st.warning("Describe the incident symptoms.")
        else:
            question = "\n".join([
                "Investigate this scenario in the synthetic environment. Cover historical evidence, "
                "potential impact, read-only diagnostic steps, runbooks, ownership and unknowns.",
                f"Application or component = {entity or 'unspecified'}",
                f"Severity = {severity or 'unspecified'}",
                f"Symptoms = {symptoms}",
                f"Observed errors = {errors or 'unspecified'}",
                f"Additional context = {context or 'unspecified'}",
            ])
            with st.spinner("Investigating…"):
                st.session_state.investigation = (question, ask(question))
    if "investigation" in st.session_state:
        question, response = st.session_state.investigation
        with st.container(key="iq-report"):
            title, download = st.columns([2, 1], vertical_alignment="center")
            title.subheader("Investigation report", anchor=False)
            download.download_button(
                "Download report", report_markdown(question, response), "incidentiq-investigation.md",
                "text/markdown", icon=":material/download:", on_click="ignore",
            )
            show_response(response)


def knowledge_explorer():
    page_heading("Knowledge Base", "Browse incident records, root-cause analyses, runbooks, and policies.")
    try:
        catalog = load_documents()
    except FeatureError as error:
        st.warning(str(error))
        return
    lookup = {doc.id: doc for doc in catalog}
    query = st.text_input("Filter the local catalog by title or ID")
    columns = st.columns(3)
    filters = {}
    for column, label, key in zip(columns, ["Document type", "Application", "Severity"],
                                  ["document_type", "application", "severity"]):
        options = sorted({doc.metadata[key] for doc in catalog if key in doc.metadata})
        option = column.selectbox(label, options, index=None)
        if option:
            filters[key] = option
    available = [
        doc.id for doc in catalog if (query.casefold() in f'{doc.id} {doc.metadata["title"]}'.casefold())
        and all(doc.metadata.get(key) == option for key, option in filters.items())
    ]
    catalog_tab, search_tab = st.tabs(["Document catalog", "Semantic search"])
    with catalog_tab:
        st.caption(f"{len(available)} documents match your filters")
        selected = st.selectbox(
            "Preview a document", available, index=None,
            format_func=lambda key: f'{key} · {lookup[key].metadata["title"]}',
        )
        if selected:
            document = lookup[selected]
            with st.container(key="iq-document"):
                st.caption(document.metadata["source"])
                st.markdown(document.page_content)
                with st.expander("Document metadata"):
                    st.json(document.metadata)
        elif available:
            empty_state("Choose a document to preview", "Select a result to see its contents and original source.")
    with search_tab:
        st.caption("OpenRouter embeds your query before Pinecone searches. Use synthetic examples.")
        with st.form("vector_search"):
            question = st.text_input("Search by meaning", placeholder="e.g. How do I troubleshoot Oracle database blocking?", max_chars=800)
            submitted = st.form_submit_button("Search Pinecone", type="primary", icon=":material/search:")
        if submitted:
            try:
                matches = pinecone_store.search(question, **filters)
            except FeatureError as error:
                st.warning(str(error))
            else:
                if not matches:
                    st.info("No indexed evidence matched the query and filters.")
                for hit in matches:
                    with st.expander(f'{hit["title"]} · {hit["score"]:.3f} similarity'):
                        source_excerpt({"kind": "Pinecone", **hit})
                        st.json(hit["metadata"], expanded=False)


def dependency_diagram(paths, entities, selected_entity=None):
    edges = {}
    for path in paths:
        for start, end, edge in zip(path["ids"], path["ids"][1:], path["edges"]):
            edges[(start, end)] = edge.get("criticality", "unspecified")
    dark = st.context.theme.type == "dark"
    fill, ink = ("#253450", "#e8edfc") if dark else ("#eef2ff", "#202b4c")
    edge_ink = "#bac7e4" if dark else "#566582"
    lines = ['digraph dependencies {', 'graph [rankdir=LR, bgcolor="transparent", ranksep=.85];',
             f'node [shape=box, style="rounded,filled", fontname="Helvetica", fillcolor="{fill}", color="#687daf", fontcolor="{ink}", margin=".19,.11"];',
             f'edge [color="#7485b5", fontcolor="{edge_ink}", fontname="Helvetica", fontsize=10];']
    for key in sorted({node for pair in edges for node in pair}):
        focus = ', fillcolor="#4947cb", fontcolor="white", color="#4947cb"' if key == selected_entity else ""
        lines.append(f'{json.dumps(key)} [label={json.dumps(entities.get(key, key))}{focus}];')
    for (start, end), criticality in sorted(edges.items()):
        label = json.dumps(f"DEPENDS_ON · {criticality}", ensure_ascii=False)
        style = ", style=dashed" if criticality == "conditional" else ""
        lines.append(f'{json.dumps(start)} -> {json.dumps(end)} [label={label}{style}];')
    return "\n".join([*lines, "}"])


def dependency_explorer():
    page_heading("Dependency Explorer", "Trace upstream dependencies and see which services may be affected downstream.")
    try:
        nodes, _ = neo4j_graph.graph_tables()
    except FeatureError as error:
        st.warning(str(error))
        return
    entities = {node["id"]: node["props"]["name"] for node in nodes if node["label"] in {"Application", "Component"}}
    with st.form("dependencies"):
        service, traversal = st.columns([3, 2], vertical_alignment="center")
        entity = service.selectbox(
            "Application or component", sorted(entities), format_func=lambda key: f"{entities[key]} · {key}",
        )
        depth = traversal.slider("Maximum hops", 1, 5, 3)
        submitted = st.form_submit_button("Explore dependencies", type="primary", icon=":material/account_tree:")
    if not submitted:
        return
    try:
        details = neo4j_graph.details(entity)
        paths = neo4j_graph.dependencies(entity, depth=depth)
        incidents = neo4j_graph.related_incidents(entity)
    except FeatureError as error:
        st.warning(str(error))
        return
    if not details:
        st.info("The selected entity is missing from the Neo4j dataset.")
        return
    st.subheader(entities[entity])
    if paths:
        with st.container(key="iq-dependency-graph"):
            st.caption("Arrows point toward dependencies. Dashed links are conditional.")
            st.graphviz_chart(dependency_diagram(paths, entities, entity))
    if details["links"]:
        st.dataframe([{
            "Related entity": link["related"].get("name", link["related"]["id"]),
            "ID": link["related"]["id"], "Relationship": link["relationship"],
            "From": link["source_id"], "To": link["target_id"],
        } for link in details["links"]], hide_index=True)
    for direction, title in [("upstream", "Upstream dependencies"), ("downstream", "Downstream potential impact")]:
        st.subheader(title)
        selected = [path for path in paths if path["direction"] == direction]
        if selected:
            st.dataframe([{
                "Entity": path["name"], "Dependency path": path["path"],
                "Criticality by hop": " → ".join(edge.get("criticality", "unspecified") for edge in path["edges"]),
            } for path in selected], hide_index=True)
        else:
            st.info("No paths at the selected depth.")
    st.subheader("Related incidents and runbooks")
    if incidents:
        st.dataframe([{
            "Incident": item["incident_id"], "Causes": ", ".join(cause["name"] for cause in item["causes"]),
            "RCAs": ", ".join(item["rca_ids"]), "Runbooks": ", ".join(item["runbook_ids"]),
        } for item in incidents], hide_index=True)
    else:
        st.info("No related incidents in the synthetic graph.")


def check_openrouter():
    key = required("OPENROUTER_API_KEY")
    try:
        with OpenAI(api_key=key, base_url=value("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
                    timeout=10, max_retries=0) as client:
            client.get("/key", cast_to=object)
    except (OpenAIError, ValueError):
        raise FeatureError("OpenRouter connection check failed.") from None
    return {"model": value("OPENROUTER_MODEL", "openai/gpt-4o-mini"), "check": "API key authenticated"}


def connections():
    page_heading("Connections", "Check the services and data that power IncidentIQ.")
    checks = [
        ("OpenRouter", ("OPENROUTER_API_KEY",), check_openrouter),
        ("Pinecone", ("PINECONE_API_KEY",), pinecone_store.stats),
        ("Neo4j", ("NEO4J_URI", "NEO4J_PASSWORD"), neo4j_graph.stats),
    ]
    tested = st.session_state.get("connection_results", {})
    if st.button("Test Connections", type="primary", icon=":material/sync:"):
        tested = {}
        with st.spinner("Checking services…"):
            for service, _, check in checks:
                try:
                    tested[service] = (True, check())
                except FeatureError as error:
                    tested[service] = (False, str(error))
        st.session_state.connection_results = tested

    descriptions = {
        "OpenRouter": "Chat and embeddings",
        "Pinecone": "Semantic retrieval",
        "Neo4j": "Graph relationships",
    }
    for (service, keys, _), column in zip(checks, st.columns(3, gap="medium")):
        with column.container(border=True):
            st.subheader(service, anchor=False)
            st.caption(descriptions[service])
            try:
                configured = all(value(key) for key in keys)
            except FeatureError as error:
                st.warning(str(error))
            else:
                if service in tested:
                    passed, detail = tested[service]
                    if passed:
                        st.success("Connected", icon=":material/check_circle:")
                        with st.expander("Connection details"):
                            st.json(detail)
                    else:
                        st.warning(detail)
                elif configured:
                    st.info("Configured")
                else:
                    st.caption("Setup needed")
    try:
        dataset = manifest()
        st.subheader("Knowledge inventory", anchor=False)
        counts = dataset["counts"]
        for column, (label, count) in zip(st.columns(4), [
            ("Documents", counts["documents"]), ("Graph nodes", counts["graph_nodes"]),
            ("Relationships", counts["graph_relationships"]), ("Sample incidents", counts["incidents"]),
        ]):
            column.metric(label, count, border=True)
        st.caption(f'{dataset["dataset_version"]} · {model_name()} · {dimension()} embedding dimensions')
    except FeatureError as error:
        st.warning(str(error))


PAGES = {
    "AI Knowledge Assistant": assistant,
    "Incident Investigator": investigator,
    "Knowledge Base Explorer": knowledge_explorer,
    "Dependency Explorer": dependency_explorer,
    "Settings / Connection Status": connections,
}
