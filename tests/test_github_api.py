import unittest
from unittest.mock import patch

from devmatch.github_api import search_issues


class GitHubIssueSearchTests(unittest.TestCase):
    @patch("devmatch.github_api._get")
    def test_page_is_forwarded_and_pagination_is_reported(self, get_mock):
        get_mock.return_value = {
            "total_count": 45,
            "items": [{
                "title": "Useful change",
                "html_url": "https://github.com/example/project/issues/7",
                "number": 7,
                "repository_url": "https://api.github.com/repos/example/project",
                "labels": [],
            }],
        }

        result = search_issues(language="Python", limit=20, page=2)

        params = get_mock.call_args.args[1]
        self.assertEqual(params["page"], 2)
        self.assertEqual(params["per_page"], 20)
        self.assertEqual(result["page"], 2)
        self.assertTrue(result["has_previous"])
        self.assertTrue(result["has_next"])

    @patch("devmatch.github_api._get")
    def test_last_page_has_no_next_page(self, get_mock):
        get_mock.return_value = {"total_count": 40, "items": []}
        result = search_issues(limit=20, page=2)
        self.assertFalse(result["has_next"])

    def test_page_must_be_a_positive_integer(self):
        for page in (0, -1):
            with self.subTest(page=page), self.assertRaisesRegex(ValueError, "positive"):
                search_issues(page=page)


if __name__ == "__main__":
    unittest.main()
