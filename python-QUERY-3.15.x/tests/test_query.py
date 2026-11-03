import json
import threading
import unittest
from http.client import HTTPConnection

from server import NotesServer
from store import MAX_LIMIT, NoteStore


class QueryMethodTest(unittest.TestCase):
    def setUp(self) -> None:
        store = NoteStore()
        store.add("HTTP QUERY", "safe search with a body")
        store.add("Groceries", "coffee and bread")
        store.add("Coffee beans", "buy more")
        self.server = NotesServer(("127.0.0.1", 0), store)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def request(self, method: str, body: object, content_type: str = "application/json") -> tuple[int, object]:
        connection = HTTPConnection("127.0.0.1", self.server.server_port)
        connection.request(method, "/api/notes", json.dumps(body), {"Content-Type": content_type})
        response = connection.getresponse()
        status, payload = response.status, json.loads(response.read() or b"null")
        connection.close()
        return status, payload

    def titles(self, body: object) -> list[str]:
        status, payload = self.request("QUERY", body)
        self.assertEqual(status, 200)
        assert isinstance(payload, list)
        return [note["title"] for note in payload]

    def test_search_criteria_travel_in_the_body_and_match_title_or_body(self) -> None:
        self.assertEqual(self.titles({"text": "COFFEE"}), ["Coffee beans", "Groceries"])

    def test_every_term_must_match_so_more_words_narrow_the_result(self) -> None:
        self.assertEqual(self.titles({"text": "coffee bread"}), ["Groceries"])

    def test_empty_query_returns_everything_newest_first(self) -> None:
        self.assertEqual(self.titles({}), ["Coffee beans", "Groceries", "HTTP QUERY"])

    def test_limit_caps_the_number_of_results(self) -> None:
        self.assertEqual(self.titles({"limit": 1}), ["Coffee beans"])

    def test_query_is_safe_and_does_not_change_the_store(self) -> None:
        before = self.titles({})
        self.titles({"text": "coffee"})
        self.assertEqual(self.titles({}), before)

    def test_invalid_criteria_are_rejected_with_bad_request(self) -> None:
        for body in ({"limit": 0}, {"limit": MAX_LIMIT + 1}, {"limit": True}, {"text": 7}, ["coffee"]):
            with self.subTest(body=body):
                self.assertEqual(self.request("QUERY", body)[0], 400)

    def test_query_requires_a_json_content_type(self) -> None:
        self.assertEqual(self.request("QUERY", {}, "text/plain")[0], 415)


if __name__ == "__main__":
    unittest.main()
