import unittest
from unittest.mock import Mock, patch

import requests

from devmatch.github_api import GitHubAPIError, _get, search_issues


class GitHubAPIErrorTests(unittest.TestCase):
    @patch("devmatch.github_api.requests.get", side_effect=requests.Timeout("timed out"))
    def test_network_error_becomes_readable_api_error(self, get_mock):
        with self.assertRaisesRegex(GitHubAPIError, "Could not reach GitHub"):
            _get("/search/issues")
        get_mock.assert_called_once()

    @patch("devmatch.github_api.requests.get")
    def test_rate_limit_error_has_helpful_message(self, get_mock):
        response = Mock()
        response.status_code = 403
        response.headers = {"X-RateLimit-Remaining": "0"}
        response.ok = False
        get_mock.return_value = response
        with self.assertRaisesRegex(GitHubAPIError, "rate limit was reached"):
            _get("/search/issues")

    @patch("devmatch.github_api._get")
    def test_search_sends_requested_page_and_returns_metadata(self, get_mock):
        get_mock.return_value = {"total_count": 45, "items": [{
            "title": "Add tests", "html_url": "https://github.com/example/repo/issues/1",
            "repository_url": "https://api.github.com/repos/example/repo", "number": 1,
            "labels": [], "comments": 0, "updated_at": "2026-01-01T00:00:00Z", "body": ""
        }]}
        result = search_issues(limit=10, page=2)
        self.assertEqual(result["page"], 2)
        self.assertEqual(result["count"], 45)
        self.assertTrue(result["has_more"])
        self.assertEqual(get_mock.call_args.args[1]["page"], 2)


if __name__ == "__main__":
    unittest.main()
