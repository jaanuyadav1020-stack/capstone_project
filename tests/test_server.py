import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from bot.server import Handler


class AssistantApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def request_json(self, path, payload=None, headers=None):
        request = Request(
            self.base_url + path,
            data=json.dumps(payload).encode("utf-8") if payload is not None else None,
            headers=headers or {},
            method="POST" if payload is not None else "GET",
        )
        try:
            response = urlopen(request, timeout=3)
        except HTTPError as error:
            response = error
        return response.code, json.loads(response.read())

    def test_health_and_chat_response_contract(self):
        status, result = self.request_json("/healthz")
        self.assertEqual(200, status)
        self.assertEqual("ok", result["status"])

        status, result = self.request_json("/api/chat", {"message": "How do I request annual leave?"})
        self.assertEqual(200, status)
        self.assertEqual("HR-LEAVE-001", result["citations"][0]["document_id"])
        self.assertEqual("§2 Requesting leave", result["citations"][0]["section"])
        self.assertEqual("fictional_sample", result["citations"][0]["status"])
        self.assertEqual("2026-01-01", result["citations"][0]["effective_date"])
        self.assertEqual(
            {"answer", "explanation", "follow_up_questions", "citations", "confidence", "handoff", "request_id"},
            set(result),
        )

    def test_contextual_follow_up_is_explained_and_cited(self):
        status, first = self.request_json("/api/chat", {"message": "How do I request annual leave?"})
        self.assertEqual(200, status)
        citation = first["citations"][0]
        status, follow_up = self.request_json(
            "/api/chat",
            {
                "message": "Can you explain this in simpler words?",
                "context": {"document_id": citation["document_id"], "section": citation["section"]},
            },
        )
        self.assertEqual(200, status)
        self.assertEqual(first["citations"], follow_up["citations"])
        self.assertIn("five working days", follow_up["explanation"])

    def test_invalid_follow_up_context_has_structured_error(self):
        status, result = self.request_json(
            "/api/chat",
            {"message": "Can you explain this?", "context": {"document_id": 4, "section": "Annual leave"}},
        )
        self.assertEqual(400, status)
        self.assertEqual("invalid_context", result["error"]["code"])

    def test_chat_rejects_non_string_message(self):
        status, result = self.request_json("/api/chat", {"message": 7})
        self.assertEqual(400, status)
        self.assertEqual("invalid_request", result["error"]["code"])
        self.assertTrue(result["request_id"])

    def test_removed_ticket_and_letter_routes_are_not_found(self):
        status, result = self.request_json("/api/tickets", {"category": "hr", "summary": "test", "confirmed": True})
        self.assertEqual(404, status)
        self.assertEqual("not_found", result["error"]["code"])
        status, result = self.request_json("/api/tickets/TICKET-1234")
        self.assertEqual(404, status)
        self.assertEqual("not_found", result["error"]["code"])
        status, result = self.request_json("/api/letters/draft", {"type": "employment_confirmation"})
        self.assertEqual(404, status)
        self.assertEqual("not_found", result["error"]["code"])

    def test_metrics_endpoint_reports_latency_and_model_cost_status(self):
        status, result = self.request_json("/metrics")
        self.assertEqual(200, status)
        self.assertIsInstance(result["chat_requests"], int)
        self.assertIsInstance(result["latency_p95_ms"], (int, float))
        self.assertIsNone(result["model_cost_usd"])

    def test_removed_workspace_endpoints_are_not_found(self):
        status, result = self.request_json(
            "/api/copilot", {"task": "summarize", "content": "A synthetic support thread."}
        )
        self.assertEqual(404, status)
        self.assertEqual("not_found", result["error"]["code"])
        status, result = self.request_json(
            "/api/recruiting/interviews",
            {"candidate_ref": "CAND-001", "role": "Sample role", "preferred_slot": "Next week", "confirmed": True},
        )
        self.assertEqual(404, status)
        self.assertEqual("not_found", result["error"]["code"])
        status, result = self.request_json("/api/recruiting/interviews/INT-1234")
        self.assertEqual(404, status)
        self.assertEqual("not_found", result["error"]["code"])


if __name__ == "__main__":
    unittest.main()
