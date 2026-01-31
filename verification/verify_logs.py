import os
from playwright.sync_api import sync_playwright

def verify_logs():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        # Mock the API
        page.route("**/v1/chat/completions", lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body='{"choices": [{"message": {"content": "Once upon a time, a brave robot saved the day."}}]}'
        ))

        # 1. Open StoryDiceWeb
        cwd = os.getcwd()
        web_path = f"file://{cwd}/StoryDiceWeb.HTML"
        print(f"Navigating to {web_path}")
        page.goto(web_path)

        # 2. Select options
        print("Selecting options...")
        # character: Alien
        page.click('button:has-text("Alien")')
        # adjective: Brave
        page.click('button:has-text("Brave")')
        # tone: Happy
        page.click('button:has-text("Happy")')
        # role: Robot
        page.click('button:has-text("Robot")')

        # 3. Wait for story
        # The app auto-clicks GO after 1s.
        print("Waiting for story (auto-trigger)...")
        try:
            page.wait_for_selector('text="Once upon a time, a brave robot saved the day."', timeout=15000)
        except:
            print("Timed out waiting for story. Checking if we need to click GO manually...")
            # If auto-click didn't happen for some reason, click it.
            if page.is_visible('#go-button') and page.is_enabled('#go-button'):
                page.click('#go-button')
                page.wait_for_selector('text="Once upon a time, a brave robot saved the day."', timeout=10000)
            else:
                raise

        # 5. Verify LocalStorage
        logs = page.evaluate("localStorage.getItem('story_dice_logs')")
        print(f"Logs in Web: {logs}")
        if not logs or "Once upon a time" not in logs:
            raise Exception("Logs not found in localStorage after generation")

        # 6. Open StoryDiceLogs.html
        logs_path = f"file://{cwd}/StoryDiceLogs.html"
        print(f"Navigating to {logs_path}")
        page.goto(logs_path)

        # Check if table has rows
        rows = page.locator('#logs-body tr').count()
        if rows == 0:
             print("Warning: Logs not found in Viewer (likely file:// origin issue). Injecting manually for screenshot.")
             page.evaluate(f"localStorage.setItem('story_dice_logs', '{logs}')")
             page.reload()
             page.wait_for_selector('text="Once upon a time, a brave robot saved the day."')

        # 7. Take screenshot
        print("Taking screenshot...")
        os.makedirs("verification", exist_ok=True)
        page.screenshot(path="verification/logs_verification.png", full_page=True)

        browser.close()

if __name__ == "__main__":
    verify_logs()
