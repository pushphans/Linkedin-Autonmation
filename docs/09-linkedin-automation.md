# 09 — LinkedIn Automation (Playwright)

All LinkedIn interaction is done with Playwright (Python) against a real browser. The backend runs on Render; Playwright needs a Chromium browser installed in the service.

## 1. Install Playwright

```bash
pip install playwright
playwright install chromium        # + playwright install-deps on Linux
# optional, to look more human:
pip install playwright-stealth
```

## 2. Login once and save the session (storage state)

Run this once (locally or as a one-off job on Render). Log in manually in the headed browser, then save storage state:

```python
# scripts/linkedin_login.py
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)  # headed once to log in
    context = browser.new_context(viewport={"width": 1280, "height": 720})
    page = context.new_page()
    page.goto("https://www.linkedin.com/login")
    # ... log in manually ...
    context.storage_state(path="storage/linkedin.json")
    browser.close()
```

Set env `LINKEDIN_STORAGE_STATE` to the path of the saved storage state file (e.g. `storage/linkedin.json`, or upload the file to the Supabase `browser_state` bucket). On every automation launch, restore the context with:

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        storage_state="storage/linkedin.json",
        viewport={"width": 1280, "height": 720},
    )
    context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    page = context.new_page()
```

## 3. Job search (tool: `search_jobs`)

Go to LinkedIn job search with keywords/location:

```python
page.goto("https://www.linkedin.com/jobs/search", params={"keywords": keywords, "location": location})
page.wait_for_selector("li[data-entity-type='job']", timeout=30000)
cards = page.query_selector_all("li[data-entity-type='job']")
for card in cards:
    title = card.query_selector("h3").inner_text()
    company = card.query_selector("[class*='company']").inner_text()
    url = card.query_selector("a").get_attribute("href")
```

Extract title, company, url (dedupe by URL).

## 4. Apply to a job (tool: `apply_job_on_linkedin`)

Open the job URL, find the apply button ("Easy Apply" or "Apply"):

```python
page.goto(job_url)
page.wait_for_selector("button:has-text('Easy Apply'), button:has-text('Apply')", timeout=30000)
```

- If "Easy Apply": set the resume file input (uploaded resume) via `set_input_files`, then click submit.
- Otherwise click "Apply", then complete the form (connect, etc.) as needed.
- Detect result: success toast / "Applied" / "Already applied"; capture status (`applied`, `skipped`, `failed`) and error message.

Use `wait_for_*` with timeouts, human-like delays (`time.sleep(random.uniform(0.5, 1.5))`), fixed viewport, and `try/except` so one failure does not kill the run. Optional: `playwright-stealth` to reduce bot detection signals.

## 5. Send a LinkedIn DM (tool: `send_linkedin_dm`)

Open a profile, click "Message", fill the message box, send.

## 6. Where results are recorded

Every job found and every apply attempt is stored via the Supabase tools (see [04-data-model.md](04-data-model.md)). "Kaha kya apply kar diya" = the `applications` rows (status + raw payload).

Full tool list: [05-agent-workflow.md](05-agent-workflow.md) (tools table).
