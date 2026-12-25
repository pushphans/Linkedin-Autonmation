# 10 — Outreach workflow (funded startups)

Workflow B. Apollo does the discovery, so **no Wellfound scraper** is used.

## Discovery

1. **Apollo Company Search:** employees `11,50`, latest funding within 180 days,
   job titles such as Flutter developer or AI engineer. Costs 1 credit per page
   of up to 100 companies.
2. **Or import** domains you pick while browsing Wellfound or the YC directory,
   through the Sheet's `Leads` tab → `POST /leads/import`.
3. **Dedupe** by domain; check the company careers page for a matching role.

> Seed is a funding stage, not a headcount. Filter on funding date and on 11–50
> employees separately.

## Find and enrich people

4. **People Search:** at this size, try founder, CTO or engineering head before
   HR. Pick **one or two** people (coverage is not complete).
5. **Enrich** only the chosen person. Request **email, not phone**; keep
   **verified addresses only**. Enrichment costs 1 credit/email; **cap 3/day**.

> Apollo People Search returns no emails. Enrichment costs 1 credit per email.
> Apollo free-plan access is uncertain (docs require a work-email account; one
> third-party test got a 403 on People Search). **Test before building.** If the
> API is blocked, export a CSV from the Apollo website and load it via
> `POST /leads/import`.

## Draft

6. **Draft under 120 words:** one real detail about the company, your most
   relevant project, resume link, and an easy way to decline. Use only the
   fixed-answers file for personal facts — never invent.

## Approve and send

7. **Approve** the first 20 emails by hand in the Sheet (Outreach `approve`
   column). Automatic sending can be switched on after that.
8. Send through Gmail (SMTP app password or Gmail API), gated by the policy gate.

## Track

9. **Track replies and bounces.** Stop follow-ups on any reply. Add opt-outs to
   the **suppression** list — never email a suppressed contact/domain again.
10. **Follow-ups:** at most 1 per contact, after 5 days, only without a reply.

## Caps (hold across all runs)

| Limit | Default |
|---|---|
| Outreach emails per day | 10 |
| People emailed per company in 30 days | 1 |
| Follow-ups per contact | 1, after 5 days, only without a reply |
| Apollo enrichment credits per day | 3 |
