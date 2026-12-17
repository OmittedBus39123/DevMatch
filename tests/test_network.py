import os
import tempfile
import unittest
from unittest.mock import patch

from devmatch import create_app


class NetworkTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = create_app(
            {
                "TESTING": True,
                "DATABASE_PATH": tmp.name + "/db",
                "DATABASE_URL": os.getenv("TEST_DATABASE_URL"),
                "OPENAI_API_KEY": None,
                "MODERATOR_IDS": "",
            }
        )
        self.client = self.app.test_client()
        self.headers = {"X-CSRF-Token": "token"}
        self.sign(1)

    def sign(self, uid):
        with self.client.session_transaction() as session:
            session["devmatch_user"] = {"id": uid, "login": f"user{uid}"}
            session["_community_csrf"] = "token"
        self.assertEqual(self.client.get("/api/community/profile").status_code, 200)

    def post(self, path, **kwargs):
        return self.client.post("/api/community/" + path, json=kwargs, headers=self.headers)

    def network(self):
        return self.client.get("/api/community/network").get_json()

    def test_social(self):
        self.sign(2)
        self.assertEqual(self.post("developers/user1", follow=True).status_code, 200)
        self.sign(1)
        thread = self.post(
            "discussions", title="How to start", body="Looking for first project advice"
        ).json["id"]
        self.sign(2)
        self.assertTrue(self.network()["alerts"])
        path = f"threads/{thread}"
        self.assertEqual(
            self.client.post("/api/community/" + path, json={"action": "like"}).status_code, 400
        )
        self.post(path, action="reply", body="Try Python")
        self.post(path, action="like")
        self.post(path, action="like")
        self.assertEqual(self.network()["likes"][0]["total"], 1)
        self.assertEqual(self.network()["streak"], 1)
        self.post(f"discussions/{thread}/report", reason="Check this")
        self.assertFalse(self.network()["reports"])
        self.assertEqual(self.post(f"review/{thread}", action="remove").status_code, 403)
        self.sign(1)
        self.assertIn("replied", self.network()["alerts"][0]["message"])
        self.app.config["MODERATOR_IDS"] = "1"
        self.assertTrue(self.network()["reports"])
        self.post(f"review/{thread}", action="remove")
        self.assertFalse(self.network()["replies"])

    @patch("devmatch.network.get_repository", return_value={"name": "example/project"})
    def test_review(self, repo):
        self.assertEqual(self.post("projects", repository="example/project").status_code, 201)
        self.assertFalse(self.network()["projects"])
        self.app.config["MODERATOR_IDS"] = "1"
        item = self.network()["pending"][0]["id"]
        self.post(f"review/{item}", action="approve")
        self.assertEqual(self.network()["projects"][0]["repository"], "example/project")

    @patch("devmatch.network.requests.post")
    def test_guide(self, send):
        self.assertEqual(self.post("guide", title="Test").status_code, 503)
        send.assert_not_called()
        self.app.config["OPENAI_API_KEY"] = "test"
        send.return_value.json.return_value = {
            "output": [{"content": [{"type": "output_text", "text": "Review the docs"}]}]
        }
        self.assertEqual(self.post("guide", title="Test").json["text"], "Review the docs")
        self.assertEqual(self.post("guide", title="Test").status_code, 429)
        self.assertFalse(send.call_args.kwargs["json"]["store"])

    def test_visit_totals(self):
        self.client.get("/")
        with self.client.session_transaction() as session:
            token = session["_logout_csrf"]
        headers = {"X-Visit-Token": token}
        url = "/api/audience"
        data = {"channel": "dev", "event": "visit"}
        self.assertEqual(self.client.post(url, json=data).status_code, 403)
        self.client.post(url, json=data, headers={**headers, "DNT": "1"})
        self.assertEqual(self.client.get(url).json, [])
        for _ in range(2):
            self.assertEqual(self.client.post(url, json=data, headers=headers).status_code, 204)
        self.assertEqual(self.client.get(url).json, [{**data, "total": 2}])
        self.assertEqual(
            self.client.post(url, json={"event": "arbitrary"}, headers=headers).status_code, 400
        )

    def test_share_card(self):
        self.client.put(
            "/api/community/profile",
            headers=self.headers,
            json={"bio": "<script>test</script>", "skills": "Rust"},
        )
        guest = self.app.test_client()
        card = guest.get("/u/user1")
        self.assertIn(b"Rust", card.data)
        self.assertNotIn(b"<script>", card.data)
        self.assertEqual(guest.get("/u/unknown").status_code, 404)
