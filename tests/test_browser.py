"""Exercise the real HTTP server in Chrome with an isolated database."""

import os
import socket
import time
import threading
import secrets
import pytest
import uvicorn
from main import app


def test_dashboard(tmp_path, monkeypatch):
    pw = pytest.importorskip("playwright.sync_api")
    monkeypatch.setenv("DREAM_DB", str(tmp_path / "browser.db"))
    with socket.socket() as sock, pw.sync_playwright() as driver:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(app, log_level="error"))
        thread = threading.Thread(
            target=server.run, kwargs={"sockets": [sock]}, daemon=True
        )
        thread.start()
        try:
            for _ in range(100):
                if server.started:
                    break
                time.sleep(0.05)
            assert server.started
            browser = driver.chromium.launch(
                channel=os.getenv("BROWSER_CHANNEL", "chrome"), headless=True
            )
            page = browser.new_page()
            page.set_default_timeout(5000)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("dialog", lambda dialog: dialog.accept())
            page.goto(f"http://127.0.0.1:{sock.getsockname()[1]}")

            def nav(name):
                page.locator("nav button", has_text=name).click()

            click = page.click
            fill = page.fill
            expect = pw.expect
            click("#demo")
            expect(page.locator("#funding")).to_contain_text("Holiday")
            click("#reset")
            expect(page.locator("#income")).to_have_value("")
            fill("#income", "70000")
            fill("#y2", "10")
            click("#builder > button")
            expect(page.locator("#estimate")).to_contain_text("Actual income")
            click("#demo")
            expect(page.locator("#sample")).to_be_visible()
            click("#theme")
            click("#legend button")
            page.locator("#year").press("Home")
            expect(page.locator("#value")).to_contain_text("Year 0")
            with page.expect_download() as download:
                click("#pdf")
            assert download.value.path().read_bytes().startswith(b"%PDF")
            nav("What-if")
            fill("#altS", "35")
            click("#scenario button")
            expect(page.locator("#comparison")).to_contain_text("PROPOSED")
            nav("EMI")
            for k, v in zip(["principal", "rate", "months"], ["12000", "0", "12"]):
                fill("#" + k, v)
            click("#loan button")
            expect(page.locator("#payment")).to_contain_text("1,000")
            nav("Assistant")
            fill("#question", "What is an emergency fund?")
            click("#chat button")
            expect(page.locator("#messages")).to_contain_text(".txt")
            click("#advice")
            expect(page.locator("#note")).not_to_be_empty()
            nav("Model")
            expect(page.locator("#metrics")).to_contain_text("GradientBoosting")
            nav("Saved")
            password = secrets.token_urlsafe()

            def credentials():
                fill("#user", "tester")
                fill("#pass", password)

            credentials()
            click("#register")
            click("#store")
            click("#list button")
            expect(page.locator("#results")).to_be_visible()
            nav("Saved")
            click("#logout")
            credentials()
            click("#auth button")
            click("#list .danger")
            expect(page.locator("#list")).to_contain_text("No saved")
            click("#erase")
            expect(page.locator("#guest")).to_be_visible()
            page.set_viewport_size({"width": 375, "height": 800})
            nav("Plan builder")
            page.select_option("#mode", label="ML estimate")
            click("#add")
            page.locator("#custom input").nth(0).fill("Travel")
            page.locator("#custom input").nth(1).fill("4")
            page.locator("#custom input").nth(2).fill("50000")
            click("#builder > button")
            expect(page.locator("#estimate")).to_contain_text("Advertised")
            for title in [
                "Overview",
                "Plan builder",
                "What-if",
                "Assistant",
                "EMI",
                "Saved",
                "Model",
            ]:
                nav(title)
                assert page.evaluate(
                    "document.documentElement.scrollWidth<=innerWidth"
                ), title
            assert not errors
            browser.close()
        finally:
            server.should_exit = True
            thread.join(5)
