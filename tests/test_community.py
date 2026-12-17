import os
import tempfile
import unittest

from devmatch import create_app


class CommunityApiTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = os.path.join(self.temp_dir.name, "test.sqlite3")
        self.app = create_app({"TESTING": True, "DATABASE_PATH": self.database, "SECRET_KEY": "test-secret"})
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def sign_in(self):
        with self.client.session_transaction() as session:
            session["devmatch_user"] = {
                "id": 42,
                "login": "test-contributor",
                "avatar_url": "https://avatars.githubusercontent.com/u/42",
                "html_url": "https://github.com/test-contributor",
            }
            session["_community_csrf"] = "test-csrf"
        return {"X-CSRF-Token": "test-csrf"}

    def test_private_profile_requires_sign_in(self):
        response = self.client.get("/api/community/profile")
        self.assertEqual(response.status_code, 401)

    def test_profile_update_and_public_profile(self):
        headers = self.sign_in()
        response = self.client.put("/api/community/profile", headers=headers, json={
            "display_name": "Test Contributor",
            "bio": "I enjoy building useful open-source tools.",
            "skills": "Python, Flask",
            "interests": "Accessibility",
        })
        self.assertEqual(response.status_code, 200)
        public = self.client.get("/api/community/profiles/test-contributor")
        self.assertEqual(public.status_code, 200)
        self.assertEqual(public.get_json()["profile"]["display_name"], "Test Contributor")

    def test_bookmarks_are_account_scoped_and_require_csrf(self):
        headers = self.sign_in()
        bad = self.client.post("/api/community/bookmarks", json={
            "issue_id": "repo#1", "issue_url": "https://github.com/repo/project/issues/1", "title": "Add docs"
        })
        self.assertEqual(bad.status_code, 400)
        saved = self.client.post("/api/community/bookmarks", headers=headers, json={
            "issue_id": "repo#1",
            "issue_url": "https://github.com/repo/project/issues/1",
            "title": "Add docs",
            "repository": "repo/project",
            "issue": {"number": 1},
        })
        self.assertEqual(saved.status_code, 201)
        listing = self.client.get("/api/community/bookmarks")
        self.assertEqual(len(listing.get_json()["bookmarks"]), 1)

    def test_follow_and_achievement_progress(self):
        headers = self.sign_in()
        response = self.client.post("/api/community/follows", headers=headers, json={"repository": "python/cpython"})
        self.assertEqual(response.status_code, 201)
        achievements = self.client.get("/api/community/achievements")
        scout = next(item for item in achievements.get_json()["achievements"] if item["id"] == "scout")
        self.assertEqual(scout["progress"], 1)
        self.assertFalse(scout["unlocked"])

    def test_discussion_validation_and_reporting(self):
        headers = self.sign_in()
        invalid = self.client.post("/api/community/discussions", headers=headers, json={"title": "Hi", "body": "Short"})
        self.assertEqual(invalid.status_code, 400)
        created = self.client.post("/api/community/discussions", headers=headers, json={
            "title": "How can we improve onboarding?",
            "body": "I would love to hear suggestions for making the first contribution experience clearer.",
            "topic": "Ideas",
        })
        self.assertEqual(created.status_code, 201)
        discussion_id = created.get_json()["id"]
        report = self.client.post(f"/api/community/discussions/{discussion_id}/report",
                                  headers=headers, json={"reason": "Test moderation report"})
        self.assertEqual(report.status_code, 201)


if __name__ == "__main__":
    unittest.main()
