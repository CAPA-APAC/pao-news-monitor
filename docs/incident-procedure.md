# If personal information is lost or exposed

One page for the PAO News Monitor. It covers the sign-in list, the mailing list, names taken from public pages, Ask AI conversations and feedback messages. Written 10 December 2026. Review it every year, and after any incident.

**Be honest about detection.** Nothing in the tool raises an alarm by itself. We find out from (a) emails the providers send us, (b) someone looking, or (c) someone telling us. The checks below only work if the provider emails go to a mailbox people read.

## Who does what

| Role | Who | Backup |
|---|---|---|
| Incident lead: decides, keeps the log | _fill in_ | _fill in_ |
| Fixes the technical problem (keys, access, workflows) | _fill in_ | _fill in_ |
| Tells CAPA leadership and affected people | _fill in_ | _fill in_ |

First contact for outsiders is events@capa-apac.org.

## How we might notice

| Signal | Where to look |
|---|---|
| Unknown sign-ins, new people with access, role changes | Supabase: Authentication logs; the tool's Admin > People list |
| Unexpected code changes or workflow runs, leaked-secret alerts | GitHub: Actions run history, organisation audit log, security alert emails |
| Sudden AI usage or spend | Each AI provider's usage page; the Admin usage panel |
| Unfamiliar sign-ins or sent mail on the monitor's Gmail | Google security alert emails; Gmail "Last account activity" |
| Unexpected site changes | Cloudflare: audit log and deployment list |
| Recaps or briefs nobody approved, mailing list changes | Tool: Status tab, Briefs, Admin > Mailing list |
| A person or a website owner tells us | events@capa-apac.org; Submit feedback (privacy or problem) |

**Monthly, 10 minutes:** read the Supabase auth log, the Admin > People list, the GitHub audit log and the Gmail activity page. Keep the providers' security emails switched on.

## First hour: stop the damage

1. Write down the time you found out and what you saw. Keep a running log from here.
2. Take away access: set suspicious people to *No access* (Admin > People); reset the password of any account involved.
3. If a key may be exposed, replace it: Supabase secret key, GitHub secrets, Gmail app password, AI provider keys (see `local-runner/.env.example` for the list).
4. Switch off the workflows that could do more harm (the send workflow first), and pause the mailing list if recipients are at risk.
5. Do not delete evidence: keep logs, screenshots and the log you started.

## Same day: understand it

- What was exposed (staff emails, mailing list addresses, Ask AI text, feedback)? Whose? How many people?
- Could it hurt them (for example phishing, or being identified as a CAPA contact)? Was the data readable or only access to it lost?
- Is it still happening?

## Telling people

- **CAPA leadership:** the same day.
- **Malaysia:** CAPA's Executive Office is in Malaysia. Under the Personal Data Protection Act, as amended in 2025, a breach likely to cause significant harm must be reported to the Personal Data Protection Commissioner within 72 hours of CAPA becoming aware, and the affected people told without delay. Whether the Act applies to this tool in full is for CAPA's legal adviser to confirm. Treat the 72 hours as the target.
- **Hong Kong:** CAPA is incorporated in Hong Kong. Telling the Privacy Commissioner for Personal Data is voluntary at present. It is recommended as soon as practicable when people could be harmed.
- **Affected people:** say what happened, what was exposed, what we have done and what they should do (for example, watch for phishing emails). Do not guess, and correct anything that turns out wrong.
- **Providers:** report to Supabase, GitHub or the AI provider if the problem is on their side.

## After

Fix the cause. Write a short note: what happened, how we found out, what we did, what changes. Update the privacy notice, the terms and this page if anything changed.
