import unittest
from unittest.mock import patch

from devmatch import create_app


class DevMatchTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({"TESTING": True})
        self.client = self.app.test_client()

    def test_homepage_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"DevMatch", response.data)
        self.assertIn(b"pagination", response.data)

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    @patch("devmatch.routes.search_issues")
    def test_issue_search_returns_paginated_json(self, search_mock):
        search_mock.return_value = {
            "issues": [{"title": "Add docs", "url": "https://github.com/example/project/issues/1"}],
            "count": 21, "page": 2, "per_page": 20, "has_more": False,
        }
        response = self.client.get("/api/issues?language=Python&page=2")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["count"], 21)
        self.assertEqual(response.get_json()["page"], 2)
        search_mock.assert_called_once_with(language="Python", topic="", limit=20, page=2)

    def test_issue_search_rejects_invalid_page(self):
        response = self.client.get("/api/issues?page=0")
        self.assertEqual(response.status_code, 400)
        self.assertIn("Page must", response.get_json()["error"])

    def test_issue_search_rejects_invalid_limit(self):
        response = self.client.get("/api/issues?limit=100")
        self.assertEqual(response.status_code, 400)

    @patch("devmatch.routes.get_repository")
    def test_repository_endpoint(self, repo_mock):
        repo_mock.return_value = {"name": "example/project", "stars": 10}
        response = self.client.get("/api/repository?name=example/project")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["stars"], 10)

    def test_repository_requires_owner_and_name(self):
        response = self.client.get("/api/repository?name=not-a-repository")
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
