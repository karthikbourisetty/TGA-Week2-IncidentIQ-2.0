import hashlib
import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from pinecone import Document as IndexedDocument
from pinecone.errors import PineconeConnectionError
from streamlit.testing.v1 import AppTest

from agent.sre_agent import Response, ask, validate_answer
from agent.tools import build_tools
from config import ROOT, FeatureError, Unavailable
from knowledge import neo4j_graph, pinecone_store
from knowledge.document_loader import chunk_documents, load_documents, validate_dataset
from knowledge.embeddings import embed
from scripts.evaluate_retrieval import EXPECTED_PATHS, fixture_paths
from scripts.ingest_neo4j import merge_graph
from scripts import ingest_pinecone
from scripts.ingest_pinecone import write_vectors


class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_documents()

    def test_dataset_validator_and_authoritative_catalog(self):
        self.assertIn("108 documents", validate_dataset())
        self.assertEqual(len(self.catalog), 108)
        by_id = {document.id: document for document in self.catalog}
        self.assertEqual(by_id["RCA-INC-164"].metadata["application_id"], "APP-KAFKA")
        self.assertEqual(by_id["RCA-INC-164"].metadata["related_document_ids"][0], "INC-164")
        self.assertNotIn("severity", by_id["POL-ESCALATION"].metadata)

    def test_invalid_document_checksum(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "data").mkdir()
            source = "data/example.md"
            (root / source).write_text("Modified", encoding="utf-8")
            catalog_path = "data/document_metadata.jsonl"
            catalog = json.dumps({"document_id": "INC-999", "source": source, "sha256": "expected"}).encode()
            (root / catalog_path).write_bytes(catalog)
            (root / "manifest.json").write_text(json.dumps({
                "files": {source: "expected", catalog_path: hashlib.sha256(catalog).hexdigest()},
            }))
            with self.assertRaisesRegex(FeatureError, "Checksum mismatch"):
                load_documents(root)

    def test_chunk_ids_and_token_guard(self):
        chunks = chunk_documents(self.catalog)
        self.assertEqual([chunk.id for chunk in chunks], [chunk.id for chunk in chunk_documents(self.catalog)])
        self.assertEqual(len({chunk.id for chunk in chunks}), len(chunks))
        found = next(chunk for chunk in chunks if chunk.id == "RCA-INC-164-chunk-000")
        self.assertEqual(found.metadata["chunk_index"], 0)
        self.assertEqual(found.metadata["dataset_version"], "synthetic-v1")
        small = chunk_documents([self.catalog[0]], lambda text: len(text) < 90)
        self.assertTrue(all(len(chunk.page_content) < 90 for chunk in small))


    @patch.dict(os.environ, {
        "OPENROUTER_API_KEY": "test-key", "EMBEDDING_MODEL": "openai/text-embedding-3-small",
        "EMBEDDING_DIMENSION": "512", "OPENROUTER_BASE_URL": "https://openrouter.ai/api/v1",
    })
    @patch("knowledge.embeddings.OpenAI")
    def test_openrouter_uses_requested_width_and_preserves_batch_order(self, factory):
        endpoint = factory.return_value.__enter__.return_value.embeddings.create
        endpoint.return_value = SimpleNamespace(data=[
            SimpleNamespace(index=1, embedding=[0.3] * 512),
            SimpleNamespace(index=0, embedding=[0.1] * 512),
        ])
        self.assertEqual(embed(["first", "second"]), [[0.1] * 512, [0.3] * 512])
        endpoint.assert_called_once_with(
            input=["first", "second"], model="openai/text-embedding-3-small",
            dimensions=512, encoding_format="float",
        )
        self.assertEqual(factory.call_args.kwargs["base_url"], "https://openrouter.ai/api/v1")
        endpoint.return_value = SimpleNamespace(data=[SimpleNamespace(index=0, embedding=[0.1] * 1536)])
        shortened = embed(["first"])[0]
        self.assertEqual(len(shortened), 512)
        self.assertAlmostEqual(sum(component ** 2 for component in shortened), 1)
        endpoint.return_value = SimpleNamespace(data=[SimpleNamespace(index=0, embedding=[0.1] * 384)])
        with self.assertRaisesRegex(FeatureError, "requires 512"):
            embed(["first"])


class PineconeTests(unittest.TestCase):
    def test_metadata_filters_and_date_validation(self):
        filters = pinecone_store.metadata_filter(
            document_type="rca", application_id="APP-KAFKA", severity="P1", start_epoch=10, end_epoch=20,
        )["$and"]
        self.assertIn({"application_id": {"$eq": "APP-KAFKA"}}, filters)
        self.assertIn({"incident_date_epoch": {"$gte": 10}}, filters)
        self.assertIn({"incident_date_epoch": {"$lte": 20}}, filters)
        with self.assertRaises(FeatureError):
            pinecone_store.metadata_filter(start_epoch=20, end_epoch=10)

    @patch("knowledge.pinecone_store.embed", return_value=[[0.5]])
    @patch("knowledge.pinecone_store.connect")
    def test_search_and_full_document_lookup(self, connection, _):
        index = Mock()
        connection.return_value.__enter__.return_value = (index, "test-host")
        chunks = [IndexedDocument({
            "_id": f"RCA-INC-164-chunk-00{number}", "_score": score,
            "document_id": "RCA-INC-164", "title": "Kafka RCA", "text": f"chunk {number}",
            "source": "data/rca/RCA-INC-164.md", "dataset_version": "synthetic-v1",
            "sha256": "fixture", "chunk_index": number, "chunk_count": 2,
        }) for number, score in enumerate((0.6, 0.9))]
        index.documents.search.return_value = SimpleNamespace(matches=chunks)
        index.documents.list.return_value = list(reversed(chunks))
        index.documents.fetch.return_value = SimpleNamespace(documents={chunk.id: chunk for chunk in reversed(chunks)})
        with patch.dict(os.environ, {"RAG_MIN_SCORE": "0.8"}):
            self.assertEqual([item["text"] for item in pinecone_store.search("Kafka")], ["chunk 1"])
        self.assertEqual([item["text"] for item in pinecone_store.get_document("RCA-INC-164")], ["chunk 0", "chunk 1"])
        self.assertEqual(index.documents.search.call_args.kwargs["include_fields"], ["*"])
        index.documents.list.return_value = []
        self.assertEqual(pinecone_store.get_document("INC-999"), [])
        index.documents.list.return_value = chunks
        index.documents.fetch.return_value = SimpleNamespace(documents={chunks[0].id: chunks[0]})
        with self.assertRaisesRegex(Unavailable, "incomplete"):
            pinecone_store.get_document("RCA-INC-164")

    @patch.dict(os.environ, {"PINECONE_API_KEY": "fake"})
    @patch("knowledge.pinecone_store.Pinecone")
    def test_connection_error_is_sanitized(self, pinecone):
        client = pinecone.return_value.__enter__.return_value
        client.indexes.describe.side_effect = PineconeConnectionError("fake-provider-message")
        with self.assertRaisesRegex(Unavailable, "Pinecone request failed") as error:
            pinecone_store.stats()
        self.assertNotIn("fake-provider-message", str(error.exception))

    @patch.dict(os.environ, {"PINECONE_API_KEY": "fake"})
    @patch("knowledge.pinecone_store.Pinecone")
    def test_integrated_index_is_rejected_before_writes(self, pinecone):
        client = pinecone.return_value.__enter__.return_value
        client.indexes.describe.return_value = SimpleNamespace(
            schema=SimpleNamespace(fields={"chunk_text": SimpleNamespace(embed=object())}),
        )
        with self.assertRaisesRegex(FeatureError, "integrated embedding"):
            with pinecone_store.connect(create=True):
                self.fail("An integrated index cannot store app-supplied vectors")
        client.indexes.create.assert_not_called()
        client.index.assert_not_called()

    def test_create_index_command_passes_chunks_to_writer(self):
        index = Mock()
        with (
            TemporaryDirectory() as folder,
            patch.object(ingest_pinecone, "ROOT", Path(folder)),
            patch.dict(os.environ, {"OPENROUTER_API_KEY": "fake", "PINECONE_NAMESPACE": "incidentiq"}),
            patch("sys.argv", ["ingest_pinecone", "--create-index"]),
            patch.object(pinecone_store, "connect") as connection,
            patch.object(ingest_pinecone, "write_vectors", autospec=True) as write,
        ):
            connection.return_value.__enter__.return_value = (index, "test-host")
            ingest_pinecone.main()
            connection.assert_called_once_with(create=True)
            write.assert_called_once()
            target, namespace, chunks, journal = write.call_args.args
            self.assertIs(target, index)
            self.assertEqual(namespace, "incidentiq")
            self.assertTrue(chunks)
            self.assertEqual(journal.parent, Path(folder) / ".incidentiq")

    @patch("scripts.ingest_pinecone.embed", side_effect=lambda texts: [[0.5]] * len(texts))
    def test_repeat_upserts_and_delete_only_after_complete_replacement(self, _):
        index = Mock()
        data = {}
        def upsert(documents, namespace):
            self.assertEqual(namespace, "test")
            data.update({row["_id"]: row for row in documents})
            return SimpleNamespace(upserted_count=len(documents))

        index.documents.upsert.side_effect = upsert
        chunks = chunk_documents(load_documents()[:2])
        with TemporaryDirectory() as folder:
            path = Path(folder) / "manifest.json"
            write_vectors(index, "test", chunks, path)
            write_vectors(index, "test", chunks, path)
            self.assertEqual(len(data), len(chunks))
            index.documents.delete.assert_not_called()
            index.documents.upsert.side_effect = RuntimeError("write failed")
            with self.assertRaises(RuntimeError):
                write_vectors(index, "test", chunks[:-1], path)
            index.documents.delete.assert_not_called()
            index.documents.upsert.side_effect = upsert
            write_vectors(index, "test", chunks[:-1], path)
            index.documents.delete.assert_called_once_with(ids=[chunks[-1].id], namespace="test")


class GraphTests(unittest.TestCase):
    @patch("knowledge.neo4j_graph.GraphDatabase.driver")
    def test_aura_uses_verified_tls_with_public_ca_bundle(self, driver):
        with patch.dict(os.environ, {
            "NEO4J_URI": "neo4j+s://test.databases.neo4j.io",
            "NEO4J_PASSWORD": "fake",
        }), neo4j_graph.connect():
            pass
        self.assertEqual(driver.call_args.args[0], "neo4j://test.databases.neo4j.io")
        self.assertTrue(driver.call_args.kwargs["encrypted"])
        self.assertIsInstance(driver.call_args.kwargs["trusted_certificates"], neo4j_graph.TrustCustomCAs)

    def test_node_picker_can_load_when_relationship_csv_is_invalid(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            graph = root / "data/graph"
            graph.mkdir(parents=True)
            (graph / "nodes.csv").write_text(
                'node_id,label,properties\nAPP-KAFKA,Application,"{""id"": ""APP-KAFKA"", ""name"": ""Kafka""}"\n',
                encoding="utf-8",
            )
            (graph / "relationships.csv").write_text(
                "source_id,target_id,relationship,properties\nAPP-KAFKA,,DEPENDS_ON,{}\n", encoding="utf-8",
            )
            self.assertEqual(neo4j_graph.graph_nodes(root)[0]["props"]["name"], "Kafka")
            with self.assertRaisesRegex(FeatureError, "Unknown graph relationship"):
                neo4j_graph.graph_tables(root)

    def test_supplied_graph_and_path_direction(self):
        nodes, edges = neo4j_graph.graph_tables()
        self.assertEqual((len(nodes), len(edges)), (136, 430))
        for entity, expected in EXPECTED_PATHS.items():
            paths = fixture_paths(edges, entity)
            self.assertEqual({path for path in paths if path.startswith("APP-")}, set(expected))
        self.assertTrue(any(
            (edge["source_id"], edge["target_id"], edge["relationship"]) == ("APP-KAFKA", "TEAM-STREAMING", "OWNED_BY")
            for edge in edges
        ))

    @patch("knowledge.neo4j_graph.connect")
    def test_invalid_arguments_stop_before_query(self, connect):
        for direction, depth in [("DELETE", 2), ("both", 6), ("upstream", True)]:
            with self.subTest(direction=direction, depth=depth), self.assertRaises(FeatureError):
                neo4j_graph.dependencies("Kafka", direction, depth)
        connect.assert_not_called()

    @patch("knowledge.neo4j_graph.connect")
    def test_impact_query_is_read_routed_and_parameterized(self, connect):
        driver = connect.return_value.__enter__.return_value
        driver.execute_query.side_effect = [
            ([Mock(**{"data.return_value": {"entity": {"id": "APP-KAFKA"}}})], None, None),
            ([Mock(**{"data.return_value": {
                "ids": ["APP-AF", "APP-SPK", "APP-KAFKA"], "entity_id": "APP-AF", "name": "Airflow",
                "edges": [{"criticality": "conditional"}, {"criticality": "required"}],
            }})], None, None),
        ]
        path = neo4j_graph.dependencies("Kafka", "downstream", 2)[0]
        self.assertEqual(path["path"], EXPECTED_PATHS["APP-KAFKA"][2])
        call = driver.execute_query.call_args
        self.assertIn("(other:IncidentIQEntity)-[:DEPENDS_ON*1..5]->(e)", call.args[0].text)
        self.assertEqual(call.kwargs["parameters_"]["depth"], 2)
        self.assertEqual(call.kwargs["routing_"], "r")

    def test_ingestion_uses_typed_merges_and_bound_properties(self):
        nodes, edges = neo4j_graph.graph_tables()
        tx = Mock()
        merge_graph(tx, "synthetic-v1", nodes, edges)
        self.assertEqual(tx.run.call_count, len(neo4j_graph.LABELS) + len(neo4j_graph.RELATIONSHIPS))
        for call in tx.run.call_args_list:
            self.assertIn("MERGE", call.args[0])
            self.assertIn("$rows", call.args[0])
            self.assertEqual(call.kwargs["dataset"], "synthetic-v1")


class ScriptedModel(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def call_tool(name, args, key):
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": key}])


class AgentTests(unittest.TestCase):
    def run_agent(self, replies, question="Investigate the synthetic Kafka environment"):
        with patch("agent.sre_agent.openrouter_model", return_value=ScriptedModel(responses=replies)):
            return ask(question)

    @patch("agent.tools.neo4j_graph.details")
    @patch("agent.tools.pinecone_store.get_document")
    def test_graph_to_vector_to_analytics(self, document, graph):
        graph.return_value = {
            "entity": {"id": "APP-ORA"},
            "links": [{"related": {"id": "TEAM-DATABASE"}}, {"related": {"id": "RB-ORA-001"}}],
        }
        document.return_value = [{
            "document_id": "RB-ORA-001", "chunk_id": "RB-ORA-001-chunk-000", "title": "Oracle blocking",
            "text": "Inspect blocking sessions.", "source": "data/runbooks/RB-ORA-001.md",
        }]
        reply = self.run_agent([
            call_tool("get_application_details", {"entity": "Oracle"}, "graph"),
            call_tool("get_knowledge_document", {"document_id": "RB-ORA-001"}, "vector"),
            call_tool("calculate_mttr", {"application": "Kafka"}, "pandas"),
            AIMessage(content="See [TEAM-DATABASE], [RB-ORA-001] and [SYNTHETIC-INCIDENT-CSV]."),
        ])
        self.assertTrue(reply.verified)
        self.assertEqual([step["order"] for step in reply.trace], [1, 2, 3])
        self.assertEqual([step["status"] for step in reply.trace], ["success"] * 3)
        self.assertEqual(len(reply.sources["RB-ORA-001"]), 2)
        self.assertIn("56.14", reply.sources["SYNTHETIC-INCIDENT-CSV"][0]["text"])
        self.assertEqual(reply.trace[0]["arguments"]["entity"], "[redacted]")

    @patch("agent.tools.pinecone_store.search", side_effect=Unavailable("Pinecone unavailable."))
    @patch("agent.tools.neo4j_graph.details", return_value={})
    def test_unavailable_empty_duplicate_and_invalid_are_distinct(self, _, search):
        reply = self.run_agent([
            call_tool("search_knowledge_base", {"query": "Kafka"}, "1"),
            call_tool("search_knowledge_base", {"query": "Kafka"}, "2"),
            call_tool("get_application_details", {"entity": "UNKNOWN"}, "3"),
            call_tool("count_incidents", {"severity": "P5"}, "4"),
            AIMessage(content="The dataset evidence is insufficient."),
        ])
        self.assertEqual([step["status"] for step in reply.trace], ["unavailable", "duplicate", "empty", "invalid"])
        search.assert_called_once()

    @patch.dict(os.environ, {"AGENT_MAX_TOOL_CALLS": "1"})
    @patch("agent.tools.pinecone_store.search")
    def test_tool_call_budget(self, search):
        reply = self.run_agent([
            call_tool("calculate_mttr", {"application": "Kafka"}, "1"),
            call_tool("search_knowledge_base", {"query": "Kafka"}, "2"),
            AIMessage(content="The bundled Kafka MTTR is 56.14 minutes [SYNTHETIC-INCIDENT-CSV]."),
        ])
        self.assertEqual(len(reply.trace), 1)
        search.assert_not_called()

    @patch("agent.tools.pinecone_store.search")
    def test_troubleshooting_requires_search_first(self, search):
        search.return_value = [{
            "document_id": "RB-KAFKA-001", "chunk_id": "RB-KAFKA-001-chunk-000",
            "title": "Kafka broker saturation", "text": "Compare broker metrics with the baseline.",
            "source": "data/runbooks/RB-KAFKA-001.md",
        }]
        replies = [
            call_tool("search_knowledge_base", {"query": "Kafka broker saturation", "document_type": "runbook"}, "1"),
            AIMessage(content="Compare broker metrics with the baseline [RB-KAFKA-001]."),
        ]
        with patch.object(ScriptedModel, "bind_tools", autospec=True, side_effect=lambda model, *_a, **_kw: model) as bind:
            reply = self.run_agent(replies, question="How do I troubleshoot Kafka broker saturation?")
        self.assertEqual(bind.call_args_list[0].kwargs["tool_choice"], "search_knowledge_base")
        self.assertTrue(reply.verified)
        self.assertEqual(reply.cited_ids, ["RB-KAFKA-001"])
        self.assertEqual([step["tool"] for step in reply.trace], ["search_knowledge_base"])

    def test_troubleshooting_without_search_is_not_an_evidence_answer(self):
        reply = self.run_agent(
            [AIMessage(content="Check broker metrics.")], question="How do I troubleshoot Kafka broker saturation?",
        )
        self.assertFalse(reply.verified)
        self.assertIn("couldn't search", reply.text)
        self.assertFalse(reply.trace)

    def test_citation_repair_uses_existing_evidence_without_repeating_tools(self):
        replies = [
            call_tool("calculate_mttr", {"application": "Kafka"}, "1"),
            AIMessage(content="Kafka's historical MTTR was 56.14 minutes."),
            AIMessage(content="Kafka's historical MTTR was 56.14 minutes [SYNTHETIC-INCIDENT-CSV]."),
        ]
        reply = self.run_agent(replies, question="What is Kafka's historical MTTR?")
        self.assertTrue(reply.verified)
        self.assertEqual(reply.cited_ids, ["SYNTHETIC-INCIDENT-CSV"])
        self.assertEqual(len(reply.trace), 1)

    def test_valid_shorthand_paths_and_formatted_source_ids_are_recognized(self):
        evidence = {"APP-AF": [{"path": EXPECTED_PATHS["APP-KAFKA"][2]}], "RCA-INC-164": []}
        shorthand = "APP-AF → APP-SPK → APP-KAFKA"
        text, cited, verified = validate_answer(shorthand + " [`RCA-INC-164`](#)", evidence)
        self.assertTrue(verified)
        self.assertEqual(cited, ["RCA-INC-164", "APP-AF"])
        self.assertIn(EXPECTED_PATHS["APP-KAFKA"][2], text)
        self.assertFalse(validate_answer("APP-SPK → APP-AF", evidence)[2])

    def test_rejects_unknown_citation_and_reversed_graph_path(self):
        evidence = {"APP-AF": [{"path": EXPECTED_PATHS["APP-KAFKA"][2]}]}
        self.assertFalse(validate_answer("See [INC-999].", evidence)[2])
        self.assertFalse(validate_answer("APP-SPK -[:DEPENDS_ON]-> APP-AF [APP-AF].", evidence)[2])
        self.assertTrue(validate_answer(EXPECTED_PATHS["APP-KAFKA"][2] + " [APP-AF]", evidence)[2])

    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "", "PINECONE_API_KEY": "", "NEO4J_URI": ""})
    def test_missing_credentials(self):
        self.assertIn("OPENROUTER_API_KEY", ask("What happened?").text)
        with self.assertRaisesRegex(Unavailable, "PINECONE_API_KEY"):
            pinecone_store.stats()
        with self.assertRaisesRegex(Unavailable, "NEO4J_URI"):
            neo4j_graph.stats()

    def test_analytics_tools_have_only_bundled_scope(self):
        tools = {tool.name: tool for tool in build_tools()}
        result = json.loads(tools["count_incidents"].invoke({"application": "Kafka"}))["data"]
        self.assertEqual(result["scope"], "Bundled historical synthetic CSV")
        self.assertEqual(result["incident_count"], 7)
        self.assertNotIn("dashboard", str(tools["count_incidents"].args))


class KnowledgeScreensTests(unittest.TestCase):
    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "", "PINECONE_API_KEY": "", "NEO4J_URI": ""})
    def test_pages_render_without_an_upload_or_cloud_credentials(self):
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        for page in [
            "AI Knowledge Assistant", "Incident Investigator", "Knowledge Base Explorer",
            "Dependency Explorer", "Settings / Connection Status",
        ]:
            with self.subTest(page=page):
                app.sidebar.radio[0].set_value(page).run()
                self.assertFalse(app.exception)
                self.assertFalse(app.file_uploader)
        app.button[0].click().run()
        self.assertEqual(len(app.warning), 3)

    def test_assistant_lists_each_cited_source_below_the_answer(self):
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("AI Knowledge Assistant").run()
        rca = {"title": "Kafka broker saturation", "source": "data/rca/RCA-INC-164.md",
               "text": "Historical mitigation", "kind": "Pinecone"}
        graph = {"title": "Dependency path", "source": "Neo4j synthetic graph",
                 "text": "APP-SPK -[:DEPENDS_ON]-> APP-KAFKA", "kind": "Neo4j"}
        response = Response(
            "See the historical RCA and the dependency path [RCA-INC-164] [APP-KAFKA].",
            sources={"RCA-INC-164": [rca, rca], "APP-KAFKA": [graph], "INC-999": [rca]},
            cited_ids=["RCA-INC-164", "APP-KAFKA"],
        )
        with patch("knowledge_ui.ask", return_value=response):
            app.chat_input[0].set_value("What happened to Kafka?").run()
        self.assertFalse(app.exception)
        self.assertIn("**Sources used**", app.markdown.values)
        self.assertEqual([item.label for item in app.expander], [
            "RCA-INC-164 · Kafka broker saturation · Pinecone",
            "APP-KAFKA · Dependency path · Neo4j",
        ])

    def test_assistant_shows_when_no_sources_or_tools_were_used(self):
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("AI Knowledge Assistant").run()
        with patch("knowledge_ui.ask", return_value=Response("MTTR means mean time to recover.")):
            app.chat_input[0].set_value("What does MTTR mean?").run()
        self.assertFalse(app.exception)
        self.assertIn("No knowledge-base sources were cited for this response.", app.caption.values)
        self.assertIn("Tool activity: no tools were called.", app.caption.values)

    def test_upload_and_filters_survive_navigation_and_stay_out_of_agent(self):
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        contents = b"incident_id,date,application,severity,root_cause,recovery_minutes\nPVT,2026-11-09,Kafka,P1,Private detail,33\n"
        app.file_uploader[0].set_value(("test.csv", contents, "text/csv")).run()
        app.tabs[2].multiselect[1].set_value(["P1"]).run()
        app.sidebar.radio[0].set_value("AI Knowledge Assistant").run()
        with patch("agent.sre_agent.openrouter_model", return_value=ScriptedModel(responses=[
            call_tool("calculate_mttr", {"application": "Kafka"}, "1"),
            AIMessage(content="56.14 minutes [SYNTHETIC-INCIDENT-CSV]."),
        ])):
            app.chat_input[0].set_value("What is historical Kafka MTTR?").run()
        self.assertIn("56.14 minutes", str(app.markdown.values))
        self.assertNotIn("Private detail", str(app.text.values))
        app.sidebar.radio[0].set_value("Incident Analytics").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.tabs[2].metric[0].value, "1")
        self.assertEqual(app.tabs[2].multiselect[1].value, ["P1"])
