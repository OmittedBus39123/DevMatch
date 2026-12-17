import shutil
import tempfile
from threading import Thread
from unittest.mock import patch

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

from devmatch import create_app

tmp = tempfile.TemporaryDirectory()
mock = patch(
    "devmatch.routes.search_issues",
    return_value={
        "count": 1,
        "page": 1,
        "has_more": False,
        "issues": [
            {
                "title": "Fix Python bug",
                "repository": "example/project",
                "number": 1,
                "url": "https://github.com/example/project/issues/1",
                "labels": ["good first issue"],
                "body": "Python bug",
                "comments": 0,
            }
        ],
    },
)
mock.start()
app = create_app(
    {"DATABASE_PATH": tmp.name + "/smoke.sqlite3", "TESTING": True, "SECRET_KEY": "temporary"}
)
server = make_server("127.0.0.1", 0, app)
Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"))
    t = b.new_page(viewport={"width": 1400, "height": 970}, reduced_motion="reduce")
    t.set_default_timeout(8500)
    errors = []
    t.on("pageerror", errors.append)
    t.goto(url)
    save = t.locator("#results .save-button").first
    save.wait_for()
    t.click("#tour")
    for _ in range(3):
        t.click("#advance")
    save.wait_for()
    t.click("#weekly summary")
    t.wait_for_selector("#picks-week a")
    t.check("#remember")
    t.reload()
    save.wait_for()
    assert "good first issue" in t.input_value("[name=topic] >> nth=0")
    t.uncheck("#remember")
    t.locator("#results summary").first.click()
    t.get_by_text("Reproduce the bug", exact=False).first.wait_for()
    save.click()
    assert t.inner_text("#saved-stat") == "1"
    t.set_viewport_size({"width": 390, "height": 844})
    assert t.evaluate("document.body.scrollWidth") == 390
    print("width", t.evaluate("document.body.scrollWidth"))
    with app.test_client() as c:
        with c.session_transaction() as s:
            s["devmatch_user"] = {
                "id": 17,
                "login": "developer",
                "html_url": "https://github.com/developer",
            }
        t.context.add_cookies(
            [{"name": "session", "value": c.get_cookie("session").value, "url": url}]
        )
    t.reload()
    save.click()
    t.wait_for_selector("#saved-results article")
    t.fill("[name=skills]", "Python")
    t.click("#profile-form button")
    t.get_by_text("Public profile saved.").wait_for()
    t.fill("[name=title]", "First discussion")
    t.fill("[name=body]", "This is a browser test for DevMatch.")
    t.click("#discussion-form button")
    t.wait_for_selector(".discussion-item")
    t.reload()
    t.wait_for_selector("#saved-results article")
    t.locator("#results .match-reason").filter(has_text="Profile: python").first.wait_for(
        state="attached"
    )
    t.fill(".discussion-item input", "A test reply")
    t.click(".discussion-item form button")
    t.wait_for_selector(".reply")
    t.get_by_role("button", name="Like · 0 likes").click()
    t.get_by_role("button", name="Unlike · 1 likes").wait_for()
    assert not errors, errors
    b.close()
server.shutdown()
mock.stop()
tmp.cleanup()
