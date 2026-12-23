# 10 — Cold Email & Outreach

Goal: discover recruiter contacts (from job results, your Gmail, and LinkedIn search) and, where an email or LinkedIn profile is found, send a cold email via your Gmail or a LinkedIn DM. Every send is recorded.

## 1. Contact discovery sources

| Source | How | Output |
|---|---|---|
| Job results | For each job's company, find people (Gmail search by company domain; LinkedIn search for the company). | Contact: company + name (if found). |
| Gmail search | Search your mailbox: `from:(@company.com)`, or from found names. | Contact with email address. |
| LinkedIn search | Search LinkedIn for people at target companies / recruiters found in job data. | Contact with LinkedIn profile URL. |

Example Gmail search query: `from:acme.com` (all emails from that domain).

## 2. Resolve each contact

For each discovered contact, determine:

- `email` — from Gmail search results, or parsed from a LinkedIn profile.
- `linkedin_url` — from LinkedIn search results.

Action per contact:

- If `email` is known → send a cold email via the Gmail API (from your Gmail). Channel: `email`.
- Else if `linkedin_url` is known → send a LinkedIn DM via Playwright. Channel: `linkedin_dm`.
- Else → no channel; contact stays `pending` (recorded, not sent).

## 3. Message drafting

The LLM (Deep Agents node) drafts the subject + body using context: the contact, the company, relevant job(s), and your resume. Drafted message is stored in `outreach_messages` (status `pending`), then sent.

## 4. Gmail search + send (tools: `search_gmail`, `send_email_via_gmail`)

Using `google-api-python`:

```python
from googleapiclient.discovery import build

creds = ...  # OAuth2 user credentials (see 11-security-privacy.md)
service = build("gmail", "v1", credentials=creds)

# Search for emails from a domain
results = service.users().messages().list(
    userId="me", q="from:acme.com", maxResults=50
).execute()
for msg in results.get("messages", []):
    payload = service.users().messages().get(
        userId="me", id=msg["id"], format="metadata"
    ).execute()
    for h in payload["payload"]["headers"]:
        if h["name"] == "From":
            email = h["value"].split("<")[-1].split(">")[0]

# Send a cold email
service.users().messages().send(userId="me", body={
    "to": [email],
    "subject": subject,
    "htmlBody": html_body,
}).execute()
```

Scopes needed: `https://www.googleapis.com/auth/gmail.send`, `https://www.googleapis.com/auth/gmail.readonly`, `https://www.googleapis.com/auth/userinfo.email`, `openid`.

Alternative: "Send mail as" (SMTP settings in Gmail) if you prefer not to use the Gmail API.

## 5. LinkedIn DM (tool: `send_linkedin_dm`)

Same Playwright flow as apply (see [09-linkedin-automation.md](09-linkedin-automation.md)): open profile, click "Message", fill the drafted message, send.

## 6. Recording

- `outreach_contacts` → one row per contact (name, email, linkedin_url, company, source).
- `outreach_messages` → one row per send attempt: channel (`email` | `linkedin_dm`), subject/body, status (`sent` | `failed` | `pending`), `sent_at`, `run_id`, `error_message`.
- Dedupe: same (contact, channel, message hash) is not sent twice (idempotent, see [07-scheduling.md](07-scheduling.md)).
- Dashboard (Cold Email page) reads these tables via the API (see [08-frontend-ui.md](08-frontend-ui.md)).
