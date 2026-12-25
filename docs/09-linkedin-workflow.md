# 09 — LinkedIn workflow

LinkedIn does not permit bots or automation extensions; accounts risk restriction
or shutdown. The default **assist** mode never touches your account.

## Assist mode (default, `LINKEDIN_MODE=assist`)

Finds and prepares everything without touching your LinkedIn account. You click
apply.

1. **Parse job-alert emails** from Gmail (IMAP) and extract title, company,
   location and link.
2. **Dedupe** by `source + external ID`; apply keyword filters.
3. **Score** the rest 0–100 with a one-line reason (LLM, against the resume
   profile). Threshold to act: 70.
4. **Scores ≥ 70** → add the job to the Sheet (Jobs tab) with prepared answers
   and a cover note.
5. **External-apply jobs** → keep the link in the apply queue so you can apply
   directly.
6. **External-apply jobs** → find one contact by company domain, then send an
   email through the Workflow B gate.
7. **Draft a LinkedIn note** for that person. You send it (non-connections need
   an invite note or InMail). Automated LinkedIn messages: **0**.

> A job-alert email carries little detail, so scores from it are rough. Paste the
> full description into the Sheet `notes` column to rescore.

## Apply queue

Assist mode writes prepared applications to the `applications` table
(`status=prepared`) and the Jobs Sheet tab. You review and click apply yourself.

## Auto mode (Phase 4) — opt-in, capped, off by default

Using this risks your LinkedIn account, even with caps. Only build this if you
accept the risk.

- Run **locally in a visible browser** with your own saved profile. You log in by
  hand.
- Submit **Easy Apply only**, at most **5 a day** (cap holds across runs).
- Answer **only** from the fixed-answers file. On an unknown question, **abandon
  and mark `needs_review`**.
- On any **CAPTCHA, verification or warning**: **stop, switch the kill switch on
  and do not retry**.

## Never do

- No CAPTCHA bypass, no stealth, no fingerprint spoofing.
- No inventing candidate facts (experience, salary, notice period).
- No automated LinkedIn messaging (0).
- No scraping Wellfound.

See [11-security-privacy.md](11-security-privacy.md).
