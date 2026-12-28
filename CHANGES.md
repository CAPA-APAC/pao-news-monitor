# Changes

Plain-language log of what changed and why, for anyone who isn't reading the code. One entry per fix or feature, newest first. See the User Guide for how to use each thing; see `_bmad-output/.../addendum.md` for technical detail.

## 2026-12-28 — Date calendar on a PC, and no more green
- **News > Filters > Dates, with a mouse:** pressing on one day and dragging to another did nothing; it now picks that range (clicking the first and then the last day still works). Choosing dates older than what was loaded kept showing the old range until the older items arrived; the new range now shows straight away. Moving the mouse no longer rebuilds the days under the pointer, and the panel uses the full height of the window so the last week is not cut off.
- **Green and teal are gone** from buttons, links, dropdowns, hover, focus, selected and pressed states on every tab. They are CAPA crimson now, or neutral grey for boxes that only inform, such as the AI suggestion. Emailed and downloaded briefs use crimson links too.
- On Projects, "Other call for comments" is now magenta (was teal) and "Implementation / effective date" is brown (was green). On Events, Associates are magenta and Regional networks brown. An approved brief has a black or white label.
- Green stays in one place: the "OK" lights for source health, beside amber and red.

## 2026-12-20 — Fix: Collect news failed with "All object keys must match"
- The previous change (old-story check) saved the old articles with two extra fields, so the batch sent to Supabase had rows with different fields and Supabase refused all of it. Collect news failed on the morning of 20 Dec (05:00) and saved nothing from that run.
- Every row in the batch now carries the same fields. A test now fails if they ever differ again. Nothing needs to be run in Supabase; the next Collect news run (or Run now on the News tab) picks up the same news, because nothing from the failed run was saved.

## 2026-12-18 — Old stories no longer arrive dated as new
- Google News dates a story by when Google last saw or updated it, not by when it was published. "Humayun becomes SAFA president" (published 2 Jan 2026) came in dated 15 Dec 2026, so the AI rated it High as fresh news and it could have gone into the brief.
- Now, for each new Google News article, Collect news opens the story the link points to and reads the date the publisher put on the page. If that is clearly older than Google's date, the page's date is saved instead. If it is **more than 30 days old, the item is saved as Removed** ("Old article check"), so it never reaches the AI rating or the brief; Filters > Show: Removed, then Restore, brings one back.
- Anything that can't be read (Google refusing, a site that blocks robots or has no date on the page) keeps Google's date as before. Up to 60 articles are checked per run, for at most 6 minutes. The run's summary shows a line such as "Article dates: 24 checked, 3 corrected, 2 older than 30 days saved as Removed, 5 unreadable".
- Items already saved with a wrong date are not changed; remove them by hand if you see one.

## 2026-12-17 — The brief is weekly (Mondays 12:00), not daily
- The brief was still being drafted every day at 12:00, covering one day, and the Brief tab said so. It is now drafted **once a week, every Monday at 12:00 Malaysia time, covering the past 7 days** (the title reads "Weekly recap"). Collect news still runs every day at 05:00, so the Monday brief reads a full week of collected news.
- **To switch it on, run `supabase/update-32.sql`** in the Supabase SQL Editor (it moves the "pao-brief" timer to Mondays). Until it is run, the daily drafts continue, but with this change a manually started Brief covers 7 days by default (the Brief tab's date pickers still work as before).
- The Brief tab text, the README and the local runner (Mondays 12:00, catches up if the PC was off) say weekly too.

## 2026-12-17 — New CAPA logo (70 years, 1957-2027)
- The header (and the OCR page) now show the 70th-anniversary logo. Light mode uses the version with black lettering; dark mode uses the version with white lettering, so the white plate that used to sit behind the old logo on dark backgrounds is gone. The browser picks the file from the device's light/dark setting. Each file is about 18 KB.

## 2026-12-17 — Privacy notice and terms of use open in a popup
- The "terms of use" and "privacy notice" links (sign-in screen, "Before you start" screen, account menu) now open the text in a popup over the page instead of a new tab, so nobody loses their place or has to find their way back. On a phone it comes up as a sheet from the bottom. Close it with the Close button, Esc, or a tap outside.
- The notice's English / Bahasa Malaysia link and its link to the terms switch the text inside the popup. Links out of the notices (events@ mail, CAPA's own privacy statement) still open separately.
- The popup shows the text of the same pages (`privacy.html`, `privacy-ms.html`, `terms.html`), which are unchanged, so the wording can't drift. Ctrl/Cmd-click or "open in new tab" still opens the plain page, and so does a failed load.

## 2026-12-17 — Admin: AI usage tables fold away
- In Admin > AI usage, "What it was for" and "Model" are now collapsible (closed to start with), and each heading says how many rows are inside. Click one to open it; it stays open when you change the period. "Price used for the estimate" looks the same as them. The totals, chart and day-by-day bars stay on show.

## 2026-12-16 — News: the All / To review / Reviewed numbers follow your filters
- Relevance (High + Medium, High only, Medium only, Low only, No relevance only) is now its own list in Filters, next to Show. Before, it shared the Show list with the review states, so choosing "High only" switched the tabs off, the tab numbers kept showing the unfiltered totals, and clicking a tab cleared the relevance choice.
- Now the tab numbers count only what matches your filters (relevance, dates, search, scan type), and clicking All, To review or Reviewed keeps the relevance you picked. The page heading names it (for example "All time · High only").
- The Filters button counts the relevance choice. A relevance saved in your browser from before (for example "High only") moves to the new list by itself.

## 2026-12-16 — News: email alerts (IFRS news alerts and similar) are tidy again
- An email alert's preview used to be the first 600 characters of the email, including a long tracking link after almost every line. One such link cannot be broken across lines, so it pushed the open article wider than the panel (the Notes box ran off the right edge and the whole list slid sideways). Fixed in three ways: the preview now shows the words only, long text always wraps inside the box, and the box can no longer grow past the panel.
- The sender shows as the name ("IFRS Foundation"), not "IFRS Foundation <news@ifrs.org>".
- "Show full email" keeps its line breaks and shows each link as [link]; the button lines up with the text above it.
- This also applies to emails already collected (the clean-up happens on screen). From the next Collect news run, newly collected emails also store a link-free preview, so their 600 characters are real text. The full email text and the item's own link are unchanged.

## 2026-12-16 — Ready for the January training: several people on the live site at once
- **Two people editing the same item.** Every item now carries a small version number. If someone else changed the item while you had it open, your save is not applied; a note under the item says who changed what ("Maria changed the rating 1 min ago, so your change was not saved") with two buttons, Use mine and Keep theirs. Nothing is silently overwritten. Needs `supabase/update-30.sql`; before it is run the site works as it did.
- **History.** Each item has a History link listing who changed the rating, category, note, title, type or PAO, and when. It shows the person's name, not their role. An AI rating is shown as "AI (model name)". Once a person has rated an item, a later AI re-run no longer overwrites it.
- **Live refresh.** The News tab checks for other people's changes every 20 seconds (and when you come back to the tab) and updates the items on screen, except the one you are editing.
- **Roles.** The Admin tab already had Team, Admin and Viewer. update-30 sets their starting ticks: Team can tag, add, remove, edit briefs and use Ask AI; Viewer can look and use Ask AI; only Admin approves or sends briefs, edits the mailing list or manages members. Everything stays editable by ticks in the Admin tab.
- **Ask AI with several people at once.** Simultaneous questions are spread over the existing free AI models (each has a per-minute allowance) instead of all waiting on the first. The same person asking the same question again while it is still running is ignored. An identical first question about the same PAO within 10 minutes reuses the stored answer (the person still gets their own saved conversation). While a question is running the Send button, Enter key, the example-question chips, "New question" and the PAO picker are locked. Claude Haiku is not part of this; the models are unchanged.
- **Ask AI conversations are private.** The database now lets a person read only the conversations they started (admins can read all), and the function refuses to continue someone else's conversation.
- **Schedule.** Collect news now starts at 05:00 and the Daily brief at 12:00 Malaysia time, both from Supabase (`supabase/update-31.sql`). The Daily brief no longer has a GitHub timer, so it cannot run twice. Starting Collect news or the brief by hand while one is already running now says so instead of starting a second. The local runner uses the same times.
- **Feedback reaches the events mailbox.** Feedback sent from the site is also emailed to events@capa-apac.org by the Send brief job, which runs at least every 4 hours (`supabase/update-29.sql`). The Admin feedback table shows "Emailed", "Email pending" or "Email failed - retrying". The privacy notice says a copy is emailed there; the Malay wording needs a native reviewer.

## 2026-12-12 — Phone layout: nothing falls off the edge, and a tidier News top bar
- Boxes that stuck out past the right edge on a phone now stay inside their card: the Standard drop-down on Projects (a long standard name no longer pushes it wider), and the Events list, where long titles, places and the "Dates to be confirmed" / "New dates suggested" labels now wrap. Checked on every tab at 390, 360 and 320 px wide.
- News top bar on a phone: search, Filters and the three-dot menu. Translate and "Update news now" (admins) moved into the three-dot menu, so the bar has three buttons instead of five. On a computer nothing moves.
- Expand all and Collapse all are now one button. The arrow shows what it will do: arrow up folds every PAO, arrow down opens them all, and it flips as soon as you open or close one yourself (it shows "fold" while any PAO is open). On a phone it is an icon beside Select and Accept all, which are icons too (with the number on Accept all); each keeps its name for screen readers.
- The six section tabs now fit across a 390 px screen without sliding sideways.

## 2026-12-12 — Collect news runs once a day, not twice
- Collect news was started twice a day: by Supabase at 05:37 Malaysia time (the one that works well) and again by GitHub's own timer, which runs hours late (the 19:28 run on the Actions page). GitHub's timer is removed from `collect.yml`. Supabase's 05:37 job and the "Run workflow" / Collect now buttons are unchanged.
- If a morning run is ever missing, Supabase's job has stopped (usually an expired `gh_dispatch_token`): start Collect news from the Actions tab, then renew the token.

## 2026-12-11 — Projects calendar: the "+N more" fold hides background periods first
- The "+N more dates this week" line was a full-width grey bar that cut the day lines and the highlighted "today" column in two. It is now a small pill at the left of the week.
- On a computer a week now folds only after 8 rows of bars (it was 5), so a normal week such as the IASB, IAASB, IESBA and IPSASB board-meeting week shows everything. When a week does fold (3 rows on a phone), the long background periods (a comment period running in from an earlier week or on to a later one) fold first and that week's own dates stay on show. Before, a meeting could be folded away while an exposure draft stayed, leaving a related item alone in the week.
- A single-day date (like the orange "IASB decision" pill) now moves up into a free spot beside the bars when there is one, for example the empty stretch before an exposure draft that starts later in the week, instead of sitting alone in the strip underneath.

## 2026-12-11 — Projects: news alerts now add the comment deadline from the page they link to
- The IFRS Foundation news alert of 10 Dec ("IASB proposes amendments to IFRS 18") is only a headline and a link, so the Projects scan found no dates and added nothing. The comment deadline is on the page behind the link.
- When a standard setter's email has links, the scan now opens up to 4 of them (only email tracking links, or links that end on a standard setter's own site such as ifrs.org, iaasb.org, ethicsboard.org, ipsasb.org) and reads the page too. Dates found there are added as dashed "from email" rows until you tick "Looks right". Nothing else on the internet is opened.
- Emails from the last 35 days that were read before and gave no dates are read once more (20 per collect run), so the IFRS 18 alert should appear after the next Collect news run.

## 2026-12-11 — Projects calendar: a busy week folds on phones
- A week with many bars (the IAASB and IESBA board-meeting week had about 20) used to list every one, so the calendar ran down the screen on a phone. A week now shows 3 bars on a phone (5 on a computer) and folds the rest into one "+N more dates this week" line. Tap it for the whole week's list, then tap a date for its details.
- Meetings of one setter on exactly the same days still merge into one bar ("IAASB · Meeting · 9 standards"). If your phone showed them one by one, reload the page once: an old open tab keeps the old calendar code.

## 2026-12-11 — Ask AI: "who is collaborating?" lists only real collaborations, and repeated headlines count once
- Asked "who is collaborating and where?", Ask AI gave a table with one row per item, most saying "No external partner named". Two causes, both fixed: the question matched no items (so it was handed the latest ones whatever they were about), and nothing told it to skip items with no partner.
- It now looks for visits, delegations, MoUs, joint or co-hosted events and congresses (for example WCOA, ACCA visits), matches "collaborating" to "collaboration", and lists only items that show organisations actually working together. If few exist it says so.
- **Clear collaboration headlines come first:** words like cooperation, partnership, MoU, joint, delegation, co-hosted or signed now count for more than generic event words, so a headline such as "VACPA strengthen international cooperation at IFAC, CAPA and WCOA 2026 career events in Korea" is picked ahead of ordinary conference notices.
- **Repeated headlines:** the same story from two news feeds ("Headline - Reuters" and "Headline") is now counted once, and Ask AI is told to treat repeats as one story (citing all the numbers together) and never to add a row or note about duplicates. If a stray one-cell remark still lands in a table, the page now shows it as a small note under the table instead of an odd extra row.
- **Save the chat window:** the two choices are left-aligned.
- **To switch it on:** redeploy the `ask-ai` Edge Function in Supabase (paste the new `index.ts` and `select.ts`, as with earlier Ask AI changes).

## 2026-12-11 — Ask AI: red instead of green, tidy numbering, folded sources, PDF and Word saving
- **Colour:** the Ask AI tab no longer uses the tracker's green. Focus rings, links, source numbers and the table header are CAPA red or neutral grey.
- **Numbering:** a numbered list in an answer counts 1, 2, 3 again (before, every item said "1."). Source numbers in the text are renumbered in the order the answer first uses them, so you no longer see jumps like 4, 9, 12. A number that is not one of the listed sources shows as an amber "?" instead of a dead link.
- **Sources folded:** under each answer, "Sources (N)" is closed by default; click to open the list.
- **Saving the chat:** "Save the chat" now asks PDF or Word instead of making a plain .txt file. **Save as PDF** opens the print window (pick "Save as PDF"); **Download Word** gives a .doc. Both look like the answer on screen: questions in grey boxes, real tables, and the sources listed in full under each answer.

## 2026-12-10 — Privacy notice, Submit feedback, shorter clean-up
- **New privacy notice** (English and Bahasa Malaysia): names CAPA and its contact (events@capa-apac.org), lists exactly what is sent to the AI providers, where data is held, how long it is kept, and how to ask to see, correct or delete it. The terms of use now name CAPA and use Hong Kong law. **Everyone is asked to agree again** the next time they sign in.
- **Submit feedback** in the account menu: ideas, problems, privacy requests, and objections from a member organisation. Admins read them under **Admin > Feedback and requests**. Run `supabase/update-28.sql` to switch it on.
- **Shorter, priority-based clean-up** (same `update-28.sql`): removed items 30 days, no relevance 6 months, Low 12 months, Medium 24 months, High 5 years; briefs 5 years; Ask AI conversations 12 months.
- The news reader now reads each site's robots.txt first and waits a second between requests to the same site.
- Recap emails now end with a link to the privacy notice and the contact address.
- The Excel reader looks for a current SheetJS file at `web/vendor/xlsx.full.min.js` first.

## 2026-12-10 — Jobs start on time: Supabase now starts them
- GitHub started the daily news collection hours late (set for 05:37, it ran at 14:05 one day). Supabase's own scheduler now tells GitHub to start **collect** at 05:37, the **brief** at 12:03 and the **events search** on Thursdays at 11:23, and checks every 5 minutes for a queued brief to send. GitHub's own timers stay on as a backup.
- **To switch it on:** add a secret `gh_dispatch_token` in Supabase > Integrations > Vault (a fine-grained GitHub token, this repository only, Actions: Read and write), then run `supabase/update-27.sql` in the SQL Editor. Test line and details are in the README ("Jobs that start on time").

## 2026-12-10 — Recap header trimmed, jobs kept switched on, 10 more events
- **Recap header:** the faint mirror reflection under the skyline is cropped off, on the Brief tab and in the email (it is the same picture file).
- **Keep jobs on (new workflow):** GitHub switches off scheduled jobs in a public repository after 60 days with no activity. On the 1st and 15th of each month a small job now switches the collector, brief, sender and events search back on. One-time setup: a repository secret `KEEPALIVE_TOKEN` (steps in the README, "Keeping the jobs switched on").
- **Second batch of events:** `supabase/seed-events-2.sql` adds 10 events (IPA, AICPA & CIMA, ICAI, AFROSAI-E, IASB, IPSASB). Paste it into Supabase > SQL Editor. Safe to run again. Four are provisional (dashed) because the days are not published yet.
- **Weekly events search:** when two events of one organisation could both match, it now picks the one whose start day is closest, so a suggestion can't land on the wrong row.

## 2026-12-10 — Brief: recap text kept off the GitHub run page, send check every 4 hours
- When the Brief workflow ran, it printed the whole recap on the GitHub Actions run page. It now prints only the counts and which AI models were used. The recap itself stays in your database and on the Brief tab.
- **Send now starts the sender straight away.** Before, it only queued the brief and waited for GitHub's timer, which ran hours late (one brief took 2h 30m). It now uses the same hidden helper as Update news and Create brief, so the email goes out within a couple of minutes. The timer still runs every 4 hours as a safety net.
- **One-time step:** the `run-workflow` function in Supabase must be updated to know about Send brief (see below), otherwise Send now behaves as before.

## 2026-12-10 — News tab: PAO names stand out, Expand all / Collapse all
- Each PAO's name above its articles now sits on a shaded bar with a crimson edge, in larger bold type, and the article count is a small pill. It no longer blends in with the headlines underneath. Works in dark mode and on phones.
- **Expand all / Collapse all** buttons are back above the list (next to Select) when you are looking at All PAOs. They open or fold every PAO in one click, and the choice is remembered when the list refreshes.

## 2026-12-10 — Events tab: a weekly search adds the next dates by itself
- **Every Thursday** (11:23 Malaysia time) the collector looks up the next edition of 24 big conferences, from each organiser's own event page and a news search, and the AI reads what it finds. It also looks for the ones with no dates yet: INCOSAI 2028, PAFA Africa Congress, AFA.
- **New editions are added automatically with a dotted outline** and an "Auto-found" label, like the Projects tab. Open one and click **Looks right** once you have checked the organiser's page, or **Edit** it. A month-only announcement is added as "Dates to be confirmed".
- **Checked in code, not trusted:** a date is only accepted if it is real, in the future, no more than 10 days long, and the words it was read from really appear in the page or headline the AI was shown.
- **Your events are safe.** Events your team typed, or from the starter list, are never changed by the search. If it finds different dates they appear as "New dates suggested" on that event, with **Use these dates** or **Ignore** (an ignored suggestion is not offered again). Nothing is ever deleted.
- **To switch it on:** run `supabase/update-26.sql` and then `supabase/seed-event-series.sql` in Supabase > SQL Editor (both safe to run again). Run the **Events** workflow once from the Actions tab to try it. It uses the same AI keys as the Brief, about 25 small AI requests a week.

## 2026-12-09 — News tab: sort by PAO (A-Z), now the default
- **The Sort menu on the News tab has a new choice, "By PAO (A-Z)", and it is what you see first.** Organisations are listed alphabetically, with each one's newest article first. "Newest" and "Oldest" work as before (organisations ordered by their newest or oldest article).
- Your choice is remembered in your browser. Anyone who had picked "Oldest" or "Newest" before keeps that choice until they change it.

## 2026-12-09 — The AI repeat check now compares what happened, not headlines
- **Why:** it only saw each article's headline, so reworded or translated copies of one story were missed, and it re-sent a month of headlines for every organisation, several days running.
- **Now:** when the AI labels a new article's relevance, it also writes one plain English sentence on what actually happened (who, what, the figures). The repeat check compares those sentences, so the same event told by different outlets or in Korean, Japanese or Chinese looks the same to it. Articles collected before this change are still compared by headline.
- **Cheaper:** it looks back 14 days (was 30), shows at most 60 items per organisation (was 120), and checks an organisation when it has something new in the last 2 days (was 3), so the same items are not sent three days in a row.
- The summary is saved as the article's AI summary. The brief's own summary is never overwritten. Your ratings are still never touched, and anything the AI hides can be restored from Filters > Show: Removed.
- Nothing to run in Supabase. It takes effect from the next collection.

## 2026-12-09 — New Events tab: the big conferences of the member organisations
- **A new Events tab** next to Projects lists the flagship conferences, congresses and summits of the organisations in the member list: World Congress of Accountants, WOFA, MIA International Accountants Conference, AICPA ENGAGE, ASOSAI, the World Bank Group and ADB meetings, and similar. Workshops, webinars and CPD seminars are left out.
- **Two views:** a calendar with the upcoming events listed by month underneath it, and a list by organisation. Filter by kind of organisation (Members, Associates, Affiliates, Stakeholders, Regional networks), by one organisation, or search by name or city. Past events are hidden unless you tick "Show past events".
- **Starter list:** 28 events with dates checked against the organisers' own pages or news reports. Three have only a month announced (WCOA 2028 Cape Town, IFRS Foundation Conference 2027, CPA Congress 2027): they show "Dates to be confirmed" with a dashed outline.
- **Not listed yet** because no dates are published: INCOSAI 2028, PAFA Africa Congress 2027, AFA 2027, ICAEW 2027, CA Sri Lanka 2027, CSOEC 2027. Many smaller organisations have no flagship event, so they show "none tracked".
- **Who can edit:** people with the *Add items* permission (+ Add event, or click an event to edit or delete it). Everyone with access can read it. Events are typed in by hand; nothing is collected automatically.
- **To switch it on:** run `supabase/update-25.sql`, then `supabase/seed-events.sql`, once each in Supabase > SQL Editor. Both are safe to run again.
- Dates move, so the page tells people to check the organiser's website before booking travel.

## 2026-12-08 — Everyone agrees to the terms of use and privacy page before using the tool
- **After signing in, a "Before you start" screen asks people to tick "I agree" to the new terms of use and the privacy page.** Nothing in the tool loads until they do. "I don't agree - sign out" is the other choice. It is asked once per version of the terms.
- **Terms of use:** a new plain-language page (`web/terms.html`): who may use the tool, what is and is not allowed, check AI output and original sources before relying on it, what is recorded, and that the tool may change or be unavailable. It is linked from the sign-in screen, the agreement screen and the profile menu.
- **The privacy page now starts with an "In short" box:** no advertising, no analytics or tracking cookies, and information is never sold. It deliberately does not say "we collect no data": the tool does store staff work emails, what staff do in it and the mailing list, and the page lists all of it.
- **The agreement is stored** with the person's email, the version and the time, so there is a record. Run `supabase/update-24.sql` once in Supabase. Until then the screen still appears and the answer is remembered in that browser only.
- **To ask everyone again** (after changing the terms or privacy page): change `TERMS_VERSION` in `web/app.js` and the "Version" line in `web/terms.html` to the same new value.
- This is a click-through agreement in the website. It is not a security lock: the data is protected by sign-in and permissions, as before.

## 2026-12-04 — Privacy page, opt-out in every recap, and safer logs and headers
- **Privacy and use of this tool:** a new page (linked from the sign-in screen and the profile menu) saying what personal information is held, who handles it (Supabase, Cloudflare, GitHub, Google, the AI providers), how long it is kept and what people can ask for. It also has a short "using the tool" note for staff.
- **Every recap now ends with an opt-out line** ("reply with unsubscribe") and carries a List-Unsubscribe header, so Gmail and Outlook show an unsubscribe option. Replies go to the admin who pressed Send; remove the person on Admin > Mailing list.
- **A failed send no longer puts a recipient's email address in the public run log.** The full error is still saved on the brief for admins.
- **The website now sends safety headers** (no framing by other sites, no content-type guessing, no camera or microphone). A full script policy is not on yet; it needs testing on the live site first.
- **Collect** now runs with read-only access to the repository, like Brief and Send.
- **Licence:** a LICENSE file (all rights reserved by CAPA) is added, so it is clear the code is viewable but not free to reuse. CAPA can swap it for MIT or Apache-2.0 if it wants reuse.

## 2026-12-03 — The AI hides repeats of the same story
- **Why:** comparing headline words misses a lot. Outlets reword headlines, add a quote or print them in another language, and the same story kept coming back (KICPA's free AI tools for exam takers, 27 times).
- **Now, after each collection,** the AI reads each organisation's headlines from the last 30 days (including ones you removed) and groups the ones that report the same specific story. The extra copies are hidden: they go to **Removed**, marked "by AI repeat check". Bring any back with Filters > Show: Removed > Restore. The same link is never checked again.
- **What it never touches:** anything you rated (High, Medium, Low or No relevance) or reviewed. It keeps the best copy (highest AI relevance, then the newest). If you already removed a copy of a story, or rated it No relevance, the other copies go too, so the story does not come back.
- It only looks at organisations with something new in the last 3 days, ignores emails and leadership / contact notices, and does nothing when no AI model answers. The Collect summary shows "AI repeat check: looked at N organisation(s), hid N repeat(s)".
- Different developments of one matter (a consultation opening, then its results) and different stories about the same organisation are meant to stay separate. If it hides something it should not have, restore it and tell us the headlines.

## 2026-12-03 — Same story in Korean, Japanese or Chinese is saved once too
- **The problem:** KICPA's "free AI tools for exam takers" story showed up about 27 times from different Korean outlets. The repeat-story check only compared Latin letters, and a Korean headline has none (the English you read is your browser's translation of a headline stored in Korean), so it found nothing in common and kept every copy.
- **Now:** Korean, Japanese and Chinese headlines are compared on their own words. For Korean, a word with a particle ("도구를") counts as the word ("도구"). For Japanese and Chinese, character pairs are compared and the organisation's name (the run every headline of that organisation shares) is not counted, so two different stories from one organisation stay separate.
- **Select repeats** in News works on these headlines as well, so the copies already in your list can be cleared in one go (the best one in each group, the one you rated highest or else the newest, is left alone; High and Medium ratings are never ticked).
- Headlines are matched by words, so a story reworded heavily by one outlet can still slip through. Use Select repeats for those.

## 2026-12-01 — Projects calendar: one bar for a crowded day
- When the same kind of date falls on the same days for several projects of one standard setter, the calendar shows **one bar** instead of one per project. The IAASB board meeting (7-10 Dec 2026) is listed once for each of its 10 projects, so it filled the month with ten bars; it is now a single "IAASB - Meeting - 10 standards".
- Click the bar to see the projects it stands for, then click one to open its own date and link. The "Coming up" list and the day view fold the same way.
- Three or more matching dates are folded; fewer are shown as before. Nothing in the database changes, and nothing is hidden: every date is still on its project in "By standard".

## 2026-11-30 — The same story from many outlets is saved once
- **The problem:** an article is saved by its link, so one piece of news printed by ten outlets (for example CA Prasanna Kumar D joining the IFAC Board) became ten articles. Removing or rating one did nothing about the others, or about the next ones to arrive.
- **Now, before saving:** each new article is compared with what that organisation already has from the last 30 days - including articles you removed or rated No relevance - and with the other new articles in the same run. If it is the same story, it is not saved. Same story = the headline words overlap closely, or both name the same person and share two more words (like IFAC and board).
- Each organisation still gets its own copy (a story about both IFAC and ICAI shows once under each). Emails and leadership/contact change notices are not affected. The Collect summary shows how many repeats were skipped.
- **Clearing what is already there:** in News, press **Select**, then **Select repeats**. It ticks the extra copies of every story in the list you are looking at. The best article of each story (the one you rated highest, otherwise the newest) is left unticked, and anything you rated High or Medium is never ticked. Check the ticks, then **Remove**.

## 2026-11-30 — Leadership/contact page watcher stops repeating itself
- **Why the same name kept coming back:** each watched leadership line also held the people printed next to it on the page, so reordering the council, or a banner or caption appearing nearby, looked like "a leadership change" - for people who had not changed at all (for example "+ CA Prasanna Kumar D | Vice-President", day after day).
- **Now it compares who holds which role**, not the raw lines: a name with its role. Honorifics (CA, Dr, Mr...), order, punctuation and neighbouring text are ignored. A genuine change (a new person, or the same person in a new role) is still reported.
- **The same change is stored once:** it keeps the same ID, so a page that flips back and forth is no longer reported again each time.
- **Quiet period:** if a page was reported as changed in the last 7 days and changes again, the new change is held back (the old snapshot is kept, so nothing is lost) and reported after the 7 days. The Status tab says "held back".
- Contact details (address, phone, email) are compared as before.
- Items already in your list are not touched. In News, tick the old repeats with **Select** and **Remove** them.

## 2026-11-30 — Select several articles to rate or remove them together
- **New "Select" button** beside Sort on the News tab. Press it and every article gets a tick box (click the row, or the box). Shift-click a second box to tick everything in between. **Select all N** ticks every article in the list you are looking at; **Clear** unticks them.
- **A bar at the bottom** shows how many are ticked and lets you **rate them all** as High, Medium, Low or No relevance, **use the AI's suggestion** for the ones that have one, or **Remove** them (it asks first, and you can restore them from Filters > Show: Removed). **Done** (or Escape) leaves Select mode.
- Rating and removing are saved in a few requests rather than one per article, show instantly, and are put back with a message if a save fails. Only people who may rate see the rating buttons, and only people who may remove see Remove.

## 2026-11-30 — Fewer articles without an AI suggestion
- Some articles in "To review" had no AI rating. The AI sometimes leaves an entry out of a big batch or gives a cut-off answer, and those articles used to wait for the next day's run. Now anything it skipped gets a second go straight away in small batches, in the same run.
- The AI now rates unrated articles up to **30 days** old (was 14), so a slow week doesn't leave a backlog behind.
- An open article with no AI suggestion now says why ("No AI suggestion yet" or "found on the first scan") instead of showing nothing.
- Still by design: articles found on a PAO's first scan are not rated, and if the AI services are out of quota or down during the run, the rest wait for the next run.

## 2026-11-30 — Account menu no longer hidden behind the News header
- Opening the account menu (top right) on the News tab could leave its first items, such as **Password**, covered by the News header bar. The menu now always sits on top. (It showed up in Microsoft Edge; the fix is the same for every browser.)

## 2026-11-30 — Accept buttons, matching header buttons, no more green hovers
- **Accept the AI's suggestion, per article and for all.** Every article that is still "to review" but has an AI suggestion now has an **Accept** button beside its rating (a tick on phones). Above the list, **Accept all (N)** applies the suggestion to every such article in the list you are looking at, after asking and showing how many of each rating (High, Medium, Low, No relevance) it is about to apply. They count as reviewed by you and can be changed afterwards.
- **Header buttons line up.** Search, translate, Filters, Update and "..." are now all the same height, and the three icon buttons the same width.
- **Hover is neutral, not green.** Hovering over buttons, menu items, the Filters panel and the PAO list now shows a light grey instead of green. Crimson is kept for the Accept and Update buttons.
- Headlines on phones no longer show a sliver of a third line.

## 2026-11-30 — "Projects Tracker" is now just "Projects"
- The tab, its page heading and the help text now say **Projects**. Nothing else changed: the tab works exactly as before and old `#standards` links still open it.

## 2026-11-30 — Translate-all button, clickable headlines, crimson buttons and a new Ask AI
- **Translate everything.** A new translate button (文/A) at the top of the News tab shows every headline in English; click it again to go back to the originals. It only translates headlines that aren't already English, remembers what it translated, and a single headline can still be flipped back with "Show original" in its open row.
- **Headlines are links again.** Click a headline to open the original article in a new tab. Click the small line above it (or the arrow, or empty space in the row) to open the row's details.
- **Buttons are CAPA crimson (#d1204e).** Update, Done, Save and the other filled buttons, the selected date/standard chips and the "to review" counts are now crimson instead of green. Links and focus outlines stay teal.
- **Ask AI redesigned.** It opens with a centred "What would you like to explore?" and one input bar. The PAO picker (searchable, "Whole region" by default) and the send arrow sit inside the bar; Enter sends, Shift+Enter starts a new line. Three suggested questions fill the box and change with the PAO you pick. Once you ask, the bar glides to the bottom, the answer reads like a page (no big box) with its sources as clickable chips, and follow-ups keep the context. Changing PAO mid-chat keeps the chat on screen and starts a new thread about the new PAO.
- **New question / Save the chat.** "New question" asks before clearing a chat you haven't saved. "Save the chat" replaces Download and saves your questions, the answers and their sources as a text file. Both are greyed out until there is something to clear or save.
- Motion is short and quiet (buttons press in slightly, the PAO list grows out of its button, the answer fades up) and switches off if your device is set to reduce motion.

## 2026-11-30 — Google News blocked: Bing News now backs it up
- **What went wrong.** Google News refuses searches that come from GitHub's servers (error 503), so on the last run every PAO's Google News search failed and the News tab got nothing from other outlets.
- **The fix.** When Google refuses a search, the collector now asks **Bing News** for the same search (same words, same country and language) and uses those results instead. They appear as normal "Google News" items, with the outlet's name and the real article link. The Status tab says "Google refused, Bing News used for N" when this happens, and only shows an error if both refuse.
- Nothing to set up: no key, no new secret. Google is still tried first, so when it works again nothing changes.
- If both are blocked at once, running the collector from a CAPA PC (local-runner) still works, because home and office connections aren't blocked.

## 2026-11-27 — News tab simplified: PAOs on the left, tidy article rows on the right
- **Two panes, not three.** The PAO list sits on the left (with a "Find a PAO" box and a plain count beside each name); the articles sit on the right, grouped under each PAO's name. Click a PAO to see only its articles; click a group's name to fold it.
- **Compact rows.** Each article is one row: where it came from and when, the headline, and a small relevance dropdown (To review, High, Medium, Low, No relevance). Click a row to open it: the summary, category, type, notes, Open source, Translate, Edit title, Move and Remove are all in there. One row is open at a time; Done closes it.
- **All / To review / Reviewed.** Three tabs above the list, each with a count, plus a Newest / Oldest sort. The old "Show" choices (High only, AI-suggested, Removed and so on) moved under the **Filters** button, which shows a number when one of them is narrowing the list.
- **No more status colours here.** The green / amber / red dots and the coloured side bars are gone from the News tab; the **Status** tab is where you check whether the collector is healthy. The relevance dropdown is plain grey, with a light tint only for High and a dashed outline when it is still just the AI's suggestion.
- **One Filter button.** Dates, relevance (Show), scan type and news type now live behind a single filter-icon button next to Search; it shows a number when any of them has been changed. The panel drops down over the list and **Done** closes it. The date calendar shows one month at a time, so it no longer fills the screen on a phone. The chosen date range is shown under the heading. Search is back to a magnifier icon that opens into a box when you tap it, sitting next to Filters.
- **Update.** The green button now just says **Update**. Refresh, Export CSV, OCR and Import are in the "..." menu beside it.
- **Keyboard.** J / K move between articles, **1 2 3 4** rate (and open the next one still to review), **O** opens the original, Esc closes the open row. When the AI has a suggestion, the open row has an **Accept** button.
- **Phone.** The PAO list becomes a drop-down above the articles, and text, buttons and spacing are a size smaller across the app. In the Projects Tracker the calendar columns are narrower with smaller event chips, and the progress-line icons are smaller.
- Repeated coverage of one event (for example WCOA) still folds into one "+N more" row.
- Typing in Category or Notes and then clicking elsewhere no longer swallows that click. The teal buttons are readable in dark mode, and every tab uses the same 1320px page width.

## 2026-11-27 — Tidier look across every tab
- **One page width.** News, Brief, Projects Tracker, Ask AI and Status now share the same width and left edge as the CAPA logo, so the page no longer jumps when you switch tabs.
- **News toolbar.** It now holds just the filters, search, **Update news** and refresh. Expand all, Export CSV, OCR and Import moved into a **More** menu.
- **Phone.** The logo and account sit on one row and the tabs on a single row under them (swipe sideways if they don't all fit), instead of four stacked rows.
- **Easier to read.** Dropdown and input outlines are darker so they stand out, and the smallest text went from 11px to 12px. Colours, logo and features are unchanged.

## 2026-11-27 — WCOA articles fold sooner
- Three articles about the same WCOA story were all still showing under KICPA, because folding only started at five. For WCOA (also "World Accountants Conference", "Olympics of accountants" and the Korean names) it now starts at **three** articles and **only the best one** stays visible; the rest sit in the "+N more about WCOA" row. Anything you marked High or Medium, or put a note on, still always stays visible. Events the monitor spots by itself still need five articles and keep three.

## 2026-11-27 — "Projects Tracker", and the standard setters fold too
- The tab is now called **Projects Tracker** (was "Stakeholder Project Tracker"). Only the name changed.
- In **By standard**, each standard setter (IASB, IAASB, IESBA ...) now has an arrow and folds like the standards under it. **Collapse all** folds everything down to the setters' names and counts; **Expand all** opens everything.

## 2026-11-26 — Stakeholder Project Tracker: each standard folds
- In **By standard**, every standard now shows as one line: its name, where it stands, a row of dots (one per step, filled when done) and the **+ Add date / Edit** buttons. Click it to open the full progress line; click again to fold it. Everything starts folded.
- **Expand all / Collapse all** sit above the list. What you open stays open while you switch between Calendar and By standard. A standard setter's group can be folded the same way.
- Also fixed: the page could scroll sideways on a phone.

## 2026-11-26 — The Standards tab is now called "Stakeholder Project Tracker"
- Only the name changed: the tab, its page heading and the messages it shows. How it works, its permission ("Add items"), the database and the `#standards` link are unchanged.

## 2026-11-26 — News tab folds repeated coverage of one event
- **A big event no longer buries an organisation's list.** WCOA 2026 in Seoul put about 15 articles under KICPA, and again under IFAC, in one week. When 5 or more articles in one organisation's list are about the same event, the best 3 stay in the list and the rest fold into one row, **"+12 more about WCOA"**, that opens when clicked.
- **Nothing is deleted.** The organisation's item count still includes everything, the brief and the AI relevance check are unchanged, and **Fold repeated coverage** (in the filters) switches it off. Searching, and the bin, always show everything.
- **What is never folded:** anything staff marked High or Medium, anything with a note, and leadership / contact change notices.
- **How it decides what is "one event":** WCOA is built in (also by its full name and its Korean name). Any other capitalised name (4 to 8 capitals, for example MOSAIC) used in 5 or more headlines counts too. The organisation's own name, other organisations' names, and common acronyms such as IFRS, ESG or ASEAN never do.

## 2026-11-26 — New Standards tab: a calendar of what the standard setters are doing
- **A new Standards tab** follows IAASB, IESBA, IASB, ISSB, IPSASB (and the other standard setters in the member list). It opens on a **calendar**: a period such as an exposure draft's comment window is a **bar** from its first to its last day; a meeting, the day a standard is issued, or an effective date is a **small block**. Each kind has its own colour and its own small icon, and you can switch kinds on and off or narrow to one standard setter or one standard.
- **By standard** lists each standard setter, then each of its standards, with a **progress line** like a parcel tracker. Every standard starts with four steps (planning / work plan, exposure draft and call for comments, post-comments meetings, implementation). **Every extra date adds a step by itself**: a second call for comments, a third meeting. Steps with no date yet are shown empty, and clicking one adds the date.
- **Dates come from emails.** The daily collection now reads each new email from a standard setter, including **PDF attachments** such as agendas and work plans, and adds the dates it states. Only dates written in the email are used (a bare "Q2 2027" is ignored), and each email is read once. Dates added this way have a **dashed outline** until someone clicks **Looks right** or edits them. Dates people typed are never changed.
- **People who may "Add items"** can add and edit standards and dates (**+ Add standard**, **+ Add date**), the same permission as adding a news item. Everyone with access can look.
- **To switch it on,** run `supabase/update-23.sql` once in Supabase. Until then the tab says so, and the daily collection skips this step.
- The tab also has a **Coming up** list (open consultations first) and works in demo mode with sample standards.

## 2026-11-13 — Add a story: pick the days to show
- **Adding a story to a brief no longer lists everything.** In the brief editor, **+ Add a story** now has a **News from** menu. It starts on **this brief's dates**, so a brief for 11 Nov shows 11 Nov news. You can switch to **Today**, **Yesterday**, **One day…** (pick any date) or **Any date**.
- **Future-dated events no longer lead the list.** Items dated in the future, such as a conference listed for March 2028, now sort to the end instead of the top.
- It shows how many stories match, and says so when nothing is found for the days chosen. Searching by words still works inside the chosen days. Nothing else about editing or saving a brief changed.

## 2026-11-08 — Run the jobs on a CAPA PC, without GitHub
GitHub suspended the account the monitor's jobs ran on, so the daily collect, the noon brief and the brief sender had nowhere to run. They can now run on an ordinary Windows PC instead.
- **Same jobs, same times (Malaysia time):** collect 05:37, brief 12:03, and the brief sender every 10 minutes. If the PC was off at the time, the job runs when it is back on (once for that day).
- **Set-up is three double-clicks:** `local-runner\setup.bat` (installs everything and opens the keys file), `run.bat` (starts it), and a shortcut in the Windows Startup folder so it starts with the PC. Steps are in `local-runner/README.md`.
- **Keys stay on that PC** in `local-runner\.env`. Use new keys: the old ones were stored at GitHub.
- `run-now.bat collect|brief|send` runs a job on demand, and `--status` shows when each last ran.
- **Not yet:** the **Update news** and **Create brief** buttons on the website still go through GitHub, so they do not work until that is switched over.

## 2026-11-07 — Accessibility and phone fixes across the site
Checked every tab (News, Brief, Brief editor, Ask AI, Status, Admin) on desktop and phone width with an automated accessibility checker; it found 8 kinds of problems and now finds none. No change to how anything works.
- **Easier to read:** amber "warning" and "Draft" labels were too pale (3.2:1); they are darker now (5.3:1).
- **Screen readers and keyboard:** each page now has a main area and a page heading; the role dropdowns on the Admin tab and the "no news" box in the brief editor have names; empty table columns say "Actions"; wide tables can be scrolled with the keyboard.
- **Phones and tablets:** buttons, dropdowns and the relevance buttons are at least 40px tall so they are easy to tap (desktop keeps the compact size).
- **Brief tab on a phone:** "Create a brief" now folds away so the brief itself is not pushed far down the page. It stays open on desktop.

## 2026-11-06 — Edit the brief as story cards
- **Edit on the Brief tab now shows each story as a card** (title, details, link and, for highlights, a summary) instead of a wall of text with long links. Use ▲▼ to reorder, **Move to…** to change a story's section (Highlights, Other key news, Also worth knowing), **Delete** (with **Undo**), and **+ Add a story** to search the tracker's news and drop one in with its link filled in. Highlights hold two stories; if full, move one out first.
- Nothing about sending changed: it saves the same text as before, so the page, **Copy for email**, **Download Word** and the mailing-list email look the same. **Edit as text** is still there for anything unusual, and older-style briefs open as text.
- You can retitle the brief and change its dates line at the top of the editor.

## 2026-11-06 — Daily brief moves to 12 noon
- The daily brief now runs at **12:03 Malaysia time** (was 07:47), so the morning is left to review the day's news before the brief is drafted. Anything you rate Low or No relevance (or retitle) before then is respected. GitHub can start scheduled jobs up to half an hour late, so expect it between 12:00 and 12:30. The brief still only makes a draft; nothing is emailed until it is approved.

## 2026-11-05 — Google News searches no longer get refused
- On the last news update **almost every Google News search failed with error 503** (only 4 PAOs got results). It was not duplicates or bad data: Google refuses a burst of searches from GitHub's servers, and the collector sent about 60 at once.
- Searches are now **spaced out** (about one every 1.5 seconds, so a full run adds roughly two minutes), **retried** after a pause when Google says 503 or 429, and if Google keeps refusing the rest are skipped so the run doesn't stall. The PAO's Google News health line says so, and pressing **Update news** again an hour later will fill the gaps.
- Websites and the email inbox are unaffected: they were fine in that run.

## 2026-11-05 — Update news and Create brief from the site
- **News tab → Update news** runs the news check now. **Brief tab → Create a brief** makes a brief for the **From / To dates** you pick (both included; quick buttons for Today, Yesterday, Last 7 / 30 days, This / Last month). Admins only. Both show *Running… → Finished* and the Brief list refreshes by itself. Nothing is sent automatically: the new brief is a draft.
- The tab and headings are now just **Brief** (no more "Weekly").
- **One-time setup:** it needs a GitHub token kept as a secret in Supabase and the new `run-workflow` function deployed (README: *Run from the site*). The page itself never holds the token.
- A brief can now cover any past dates (up to 92 days); it stops at the end date instead of running to today. A brief for dates that overlap earlier unedited drafts replaces those drafts.

## 2026-11-05 — Emails link to the story; one email is one item
- An email item's title now links to the **link inside the email** (the headline link, e.g. the IFRS page), not to a Gmail search that only the inbox owner can open. Tracking redirects from newsletters are followed to the real page when possible. Emails with no link keep the Gmail link. Older emails are re-linked automatically on the next collection.
- **One email is now one item.** PAOs that share a website (IASB and ISSB are both ifrs.org) each got their own copy of every IFRS email, so a Low rating or a title edit on one copy didn't reach the other, which still went into the recap with its AI suggestion and the old title. New emails go to the one PAO they talk about most (the first listed if none), and the recap treats existing copies as one: a Low / No relevance rating on any copy keeps all of them out, and the copy you reviewed is the one shown.

## 2026-11-05 — Daily brief and a new recap header
- The brief now runs **every day** at 7:45am Malaysia time and covers the past day. Nothing is sent automatically: each draft still needs an admin to approve it. To make one now, run **Actions → Daily brief**.
- New header picture (`web/recap-header.jpg`): the skyline, with its empty top trimmed. It has no CAPA logo, so add one if you want it.

## 2026-11-03 — Patch notes on the Admin tab
- The **Admin** tab lists what changed on the tracker: the date and title of each change, newest first (the latest 10, with *Show all*).
- The list comes from this file. After adding an entry here, run `python tests/make_patch_notes.py` to update it; a test fails if you forget.

## 2026-11-02 — AI usage on the Admin tab
- The **Admin** tab has a new **AI usage** panel, for admins only (the database also lets only admins read it): requests, tokens in and out, an estimated price, tokens per day as a bar chart, and tables by job (Ask AI, daily relevance check, brief tagging, highlight explanations) and by model. Pick any From and To dates (UTC, the days AI providers bill by) to match a billing cycle, or use *This month*, *Last month* or *Last 30 days*.
- Every AI answer is logged as one row: when, which job, which model, how many tokens in and out. **No question, answer or article text is stored.**
- The estimated price uses rates you can change under *Price used for the estimate* (default: Claude Haiku 5.5, $0.10 in / $0.50 out per 1M tokens). Most models the tracker uses are on free plans, so this is what the same work would cost on a paid model, not a bill.
- Needs `supabase/update-22.sql` run once, and the **Ask AI** function redeployed (so its answers are logged too). Until then the panel says usage isn't being logged yet; nothing else is affected, and a missing table never stops an answer or a run.
- Only answers are logged. Failed or skipped attempts on a model that ran out of quota are not counted.

## 2026-11-02 — Delete a brief; delete removed items for good
- **Weekly Brief → Delete** (admins, or anyone with *Approve briefs*): deletes the brief after a confirmation. A brief queued to send must have sending cancelled first. Deleting a brief that was already emailed doesn't affect the email.
- **Delete for good** on removed items (anyone with *Remove items*): under **Show: Removed**, each item has *Delete for good*, and the summary line has *Delete all N removed for good*. Only removed items can be deleted. Deleted items are remembered by fingerprint, so the daily collection never brings them back. (Removed items are still deleted automatically after 90 days.)
- Needs `supabase/update-21.sql` run once in the SQL Editor.

## 2026-11-02 — Recap fixes: no own briefs from the inbox, no repeated stories, tidier titles
- The brief is emailed To the monitor's own inbox (everyone else is in BCC). The daily inbox check then picked it up as an "email" item under every PAO it mentions, so the recap listed "CAPA weekly intelligence brief" over and over.
- The inbox check now skips the monitor's own briefs: recognised by a hidden header the sender adds, the brief's subject line (also when someone forwards or replies to it), or coming from the monitor's own address. Real emails that mention CAPA are still collected.
- The recap also leaves out any earlier brief that is already in the tracker.
- **Same story twice**: when two sources report the same story with different headlines (even with names spelt differently, like "Shahazan Yacob" and "Syahazan Yaacob"), the recap shows it once, in its best place (staff-reviewed first). Stories that only share a word or two ("ICAI issues guidance on...") both stay.
- **Recap header**: one picture, `web/recap-header.jpg` (CAPA's sharp logo and the full skyline, so no buildings are cut off), shown whole on the page, in Copy for email, in Word and in the email, with the date and title below it. To change the header, replace that file (see the README).
- **Messy titles**: website links that carry the teaser text after the headline ("... sustainable future 28th Oct 2026 This report explores ...") are cut at the date, and very long titles are shortened.
- Needs `supabase/update-20.sql` run once: it hides the copies already collected (Show: Removed brings them back).

## 2026-11-02 — The brief becomes a recap in CAPA's newsletter layout; a cleaner website
- **New recap layout** (from the CAPA newsletter template): the CAPA banner, the date and a big title ("Weekly recap", or "Daily recap" for one day), then **Highlight 1** and **Highlight 2**, **Other key news** down the right, and **Also worth knowing** underneath. The same layout is used on the Weekly Brief page, in Copy for email, in Download Word and in the email that goes to the mailing list.
- **No footnotes or numbers**: every story's title is the link to its page.
- **Highlights**: the two most important stories (staff High first, then AI-suggested High). The AI writes 2-3 sentences for each from the article's own page (or the collected excerpt) - what happened and why it matters to PAOs in the region. Without an AI model, the excerpt is shown instead.
- **Other key news**: the rest of the High stories. Opportunities to comment and leadership changes always count as High and are labelled. **Also worth knowing**: Medium stories, plus untagged stories the tagger rated notable.
- The recap is laid out by code, not written by the AI, so nothing is invented around the stories. It is still plain text underneath, so **Edit** works as before (keep the section headings).
- Older briefs still show in their original format.
- **Website look** (using Apple's design guidelines for web apps): calmer neutral background so CAPA's crimson stands out where it means something (the current tab and the recap), clearer group headings, cards with soft shadows, larger click targets (buttons at least 32px tall), a translucent filter bar, a visible keyboard focus ring everywhere, and no animation for people who turn motion off. All colours meet the 4.5:1 contrast minimum.
- No database change. The new layout applies to briefs written from the next run.

## 2026-11-02 — Regional network group, a names-only leaders list, and leadership questions in Ask AI
- **Regional network**: a new group on the News page (after Stakeholders) with three organisations: MIA (Malaysian Institute of Accountants), ISCA (Institute of Singapore Chartered Accountants) and MICPA (Malaysian Institute of Certified Public Accountants). The daily collection watches their websites, news and leadership pages from its next run. New organisations can be put in this group on the Members screen.
- **Finding the President**: when a website's links never say "leadership" (or the pages found name nobody), the daily page watch now searches the site for "president" and tries a few common page addresses. A page only counts if it names a top role. These extra tries are quiet: a miss is not reported as an error. Pages set by staff (leadership_url) are always used as they are.
- **Leaders on file**: a small list of each organisation's President, Deputy President(s) and Vice President(s) - names only, read by the daily collection from the organisation's own leadership page, with the page address and the date read. Nothing else about the person is stored. A name is kept only if it appears word for word on that page, so the AI can't add a name the page doesn't show; if the AI finds nobody, the names already on file are kept. Each organisation is read again when its leadership page changes, or at least once a month (15 organisations per day while the list fills up).
- **Ask AI**: questions like "who is their president?" (also VP, chair, CEO, council, board, leadership) now get the leaders on file and the lines saved from the leadership page, with dates. Ask AI says "(leadership page, read <date>)", gives both names with dates if the news or background disagrees, and says it doesn't know when nothing names the person. Whole-region questions get the list for every organisation.
- Needs: (1) run `supabase/update-19.sql` once in the SQL Editor, (2) redeploy Ask AI from PowerShell - same command as before. The leaders list fills in over the next few daily runs.

## 2026-11-02 — Edit an item's title
- Staff who can tag items now see **Edit title** under each news item. Type the corrected title and press Enter (or Save); Escape cancels.
- The original title is kept and shown under the item ("Title corrected · was: …"), so a change can always be seen and undone.
- When a title changes, the AI's one-line summary and themes for that item are cleared, because they were written from the old title. The next weekly brief tags the item again from the corrected title. The daily collection never overwrites an existing item, so a corrected title stays corrected.
- A title can't be left empty.
- Needs `supabase/update-18.sql` run once in the SQL Editor. Until then, saving a title shows a message asking for the update.

## 2026-10-30 — Background profiles for PAOs, and CAPA's own background in Ask AI
- Each PAO can now have a short **background profile**: who they are, their leaders, what they are doing now, how they connect to CAPA, what is not known, and the public sources behind each line, with a "last checked" date.
- **Ask AI** gives the profile to the AI as "Background on file", kept separate from the numbered news items. So a question like "profile CA Sri Lanka" can use it. The AI is told to label these facts "(background on file)", say how old they are, and say plainly what the profile doesn't cover.
- Profiles are written for **31 organisations**: 15 member PAOs (CPA Australia, IPA, ICAB, ICMAB, FICA, ICAI, ICMAI, JICPA, MonICPA, ICAN, CA ANZ, ICMA Pakistan, PICPA, CPA PNG, CA Sri Lanka), IFAC, the IASB, ISSB, IESBA, IPSASB and IAASB, and AFA and SAFA. Drafted from public pages on 30 Oct 2026 (mostly by GPT), then spot-checked. CAPA staff then corrected leaders for PICPA and CPA PNG and confirmed the CAPA board. Eight more members (HKICPA, CA Maldives, CICPA, KICPA, AAT Sri Lanka, CMA Sri Lanka, AICPA, VACPA) have short staff-provided cards; only ICAP and SIA have none.
- Ask AI also gets a short **CAPA background**: history, members, board, committees, strategy, events and partners (as of 30 Oct 2026, from CAPA's website). The tagging prompts are unchanged.
- Public facts only - nothing confidential goes in a profile. Whole-region questions don't use profiles yet.
- Profiles can't be edited on the Members screen yet; for now they are set with SQL.
- Needs: (1) run `supabase/update-17.sql` once in the SQL Editor, (2) redeploy Ask AI from PowerShell - same command as before.

## 2026-10-28 — Admin > People: Delete button
- Admins can delete a row on **Admin > People** (for example a typo or a test email), not only set it to **No access**.
- Never signed up: the row disappears completely. Already signed up: their login still exists, so they stay listed as *Access removed* (still no access) until the login is deleted in Supabase > Authentication > Users. The web page can't delete logins, because that needs the secret key.
- You can't delete yourself; there must always be at least one admin.
- Needs `supabase/update-16.sql` run once in the SQL Editor.

## 2026-10-28 — Ask AI is now a tab inside the tracker
- Switching between News, Weekly Brief, Ask AI and Status no longer reloads the page, and an Ask AI conversation is still there when you come back to the tab.
- Old links and bookmarks to `ask-ai.html` forward to the new tab.
- Nothing changes in how answers are produced (same `ask-ai` function, no redeploy needed for this).

## 2026-10-28 — Layout: Status page, account menu, and Ask AI evidence rules
- **Top bar** is the same on every page: CAPA logo, then News, Weekly Brief, Ask AI and Status. Your name, Password, Admin (admins only) and Sign out are in the menu at the right.
- **Status** is its own tab: last check, email inbox, sources needing a look, and every organisation's source health. Health messages no longer appear inside each PAO's box (the coloured dot stays).
- **Filter bar** now holds OCR, Import, Refresh and Search (the magnifier opens a search box).
- **Ask AI** answers: line breaks written as HTML are shown as real breaks; answers must state only what the collected items say, use the items' dates, and label anything else as general background. This needs the `ask-ai` function redeployed to take effect.

## 2026-10-26 — Ask AI: "Whole region" questions, and cleaner article picking
**Whole region (all PAOs):** a new first option in Ask AI's picker. Ask things like "how are PAOs approaching AI adoption, and what concerns are they raising?" and it answers across the whole network, naming which PAO each point comes from (the Sources list shows the PAO too).
- How it picks articles: from everything collected in the last 12 months, it finds items matching your question (using the themes the brief already tags, like "AI & digitalisation", plus words from your question), most important first, **at most 4 per PAO** so one busy PAO can't drown out the rest, 30 in total.
- A vague question ("what's going on across the region?") gets the most important recent items instead.
- **Time periods in the question are respected** (single PAO too): "past 24 hours", "today", "this week", "last 3 months", "past 2 weeks" etc. limit it to items from that period. If nothing was collected then, it says so. A follow-up keeps the first question's period.
- Follow-up questions keep the same set of articles, so "tell me more about [3]" still means the same article.
- Limits, said plainly in the answer: it only knows what the monitor has collected, so it's a sample of CAPA's network, not the whole region, and it knows nothing about countries outside the network. No web search.

**Cleaner picking for every Ask AI question (single PAO too):**
- The same story collected twice now counts once, so it no longer uses up two of the 30 slots.
- Items the AI rated Low / No (and nobody has reviewed) are left out, the same as staff-tagged Low / No.
- Old first-scan links are left out.

**Needs:** (1) run `supabase/update-15.sql` (lets whole-region conversations take follow-up questions; without it, each whole-region question starts fresh), (2) redeploy Ask AI from PowerShell - same command as before.

## 2026-10-26 — AI-suggested relevance (you still decide) + calendar date filter
**AI suggests a relevance label for every new item** (from your Automated Article Relevance Framework v2.0):
- After each daily collection, the AI reads each new item and suggests **High / Medium / Low / No relevance** with a one-sentence reason. It judges substance against CAPA's remit and the member/stakeholder list, not keyword matches.
- **Caps:** exams, awards, webinars, event promotion, ceremonial meetings, routine appointments, generic corporate news and local tax / market / political stories are **Low** at most (or No if routine or unrelated), unless the item shows a real change. A member PAO's new President / CEO / Secretary-General is High (changed on 2026-10-28; it was Medium).
- **On each item:** "AI suggests Low: routine exam results…" with the suggested button outlined. Click the outlined button to confirm it, or click any other button to override. Every item can be overridden. The AI's original suggestion is never overwritten; if you disagree it stays visible as "AI suggested …" so there's a record.
- **Until someone reviews it, the suggestion counts:** the default view hides AI-said "No relevance" items, the High/Medium filters include AI suggestions, and the weekly brief uses them (marked "suggested, not yet reviewed" to the AI writer). Your label always wins.
- **New Show options:** "AI-suggested, not yet reviewed" and "AI said Low / No - spot-check these" (for the weekly check of what the AI left out). Export CSV has two new columns: AI suggestion and AI reason.
- Uses the same free AI providers as the brief; up to 300 items a day, items already tagged by staff are skipped.

**Calendar date filter:** the Period dropdown is now **Dates**: quick ranges (24 hours, 7 / 30 / 90 days, 12 months, all time) plus a two-month calendar. Click a start date and an end date (or the same day twice). Each day shows how many items are dated that day. Your choice is remembered.

**Needs:** run `supabase/update-14.sql` in the Supabase SQL Editor. Until then the tracker and collector work as before, just without suggestions. No Ask AI redeploy needed.

## 2026-10-26 — Fix: "Open for comment" said "None this week" with a consultation waiting
**What happened:** the ISSB nature-related disclosures consultation (IFRS email, 22 Oct) was tagged **Opportunity to comment** and **High**, and it was sent to the AI with a note to put it under Open for comment. With 70 items in the list, the AI missed it and wrote "None this week."

**What changed:** the brief no longer relies on the AI for this. After the AI writes the brief, the code checks that every item tagged Opportunity to comment is cited under **Open for comment**, and adds a plain bullet (PAO, one-line summary, citation) for any it left out. If the AI covered them all, nothing changes.

**Needs:** nothing to run. Applies from the next brief. This week's draft still needs the ISSB item added by hand (or ask for the brief to be regenerated).

## 2026-10-23 — Smarter website scanning (page-pattern matching)
**Why:** the website scanner only trusted links whose address *looked* like news (a date, an ID number, or words like "news" or "press"). Many PAO sites use plain addresses like `/stories/council-appoints-new-ceo`, so their articles were missed, or the scanner fell back to "loose matching" and picked up junk links.

**What changed** (idea borrowed from the Scrapling library, written ourselves so there's no new add-on to maintain):
- **Spots the page's list of articles by its layout.** News pages show articles as a repeated list of cards or rows. The scanner now finds that repeated block, and takes its links even when the address has no news-like hint. Short menu links (Join, Exams, Shop) are ignored.
- **Adapts to redesigns.** It looks at the layout fresh on every run, so when a PAO redesigns its site the scanner finds the new list on its own instead of needing a new setting.
- **Better dates:** if an article card has a proper date tag, that date is used.
- **No flood of old articles:** the first time pattern matching reads a page, the older articles it finds there are saved as **first scan** (hidden by default), exactly like a newly found page. From the next day, new articles found this way appear as normal.
- Applies to every PAO automatically. Sites with a `link_selector` set keep using it. Anti-bot features from Scrapling were deliberately left out.

**Watch for:** a few non-news links that sit in a repeated block with long titles (e.g. a grid of "Become a member today" boxes) might appear. Tag them **No relevance**. The run summary now says "N link(s) found by page-pattern matching" for each site where it helped.

**Needs:** nothing to run. Takes effect from the next daily collection.

## 2026-10-23 — NewsAPI removed from the daily run
**Why:** NewsAPI's free plan doesn't allow production use, and its results were arriving later than Google News. Google News is now the only news-search source.

**What changed:** the daily collection no longer calls NewsAPI, and the `NEWSAPI_KEY` setting was removed from the scheduled job. The NewsAPI code is still in the repository but nothing runs it. Tests still pass.

**Needs:** nothing to run. You can delete the `NEWSAPI_KEY` secret in GitHub once this is merged.

## 2026-10-22 — Ready for Supabase's 30 October permission change
**Why:** from 30 Oct 2026 Supabase stops automatically giving the website and the collector access to newly created tables. Your current tables are unaffected - but moving to CAPA's main Supabase account means creating every table again, and a test on a fresh database showed that would have broken almost everything: the collector couldn't save anything and the website couldn't list PAOs or items.

**What changed:** new `supabase/update-13.sql` spells out every table permission instead of relying on the automatic ones: signed-out visitors get nothing; signed-in staff get exactly what the website uses (and the existing role permissions still decide which rows they can see or change); the collector, brief writer and Ask AI get full access. It also removes a few broad automatic permissions the site never used (e.g. a "delete items" permission that was already blocked by row security). Tested on a brand-new database with no automatic permissions and on a copy of the current setup - both behave identically, and everything that should be blocked still is.

**Needs:** run `supabase/update-13.sql` on the current project now (safe, changes nothing visible), and remember it's the last file to run on any new project - see README "Moving to a new Supabase project".

## 2026-10-22 — Fix: false "Leadership change" alerts from page-view counters
SIA's council page shows a visit counter ("Hits: 933") right next to the Vice-President's title, so every visit to the page looked like a leadership change (933 → 947). The page watch now ignores page-view counters ("Hits", "Views", "Visitors", "Online now") and "Last updated …" stamps on leadership and contact pages - in both the old and new copy, so there's no final false alarm when this goes live. Real changes next to a counter are still caught. The existing false SIA alert can be tagged **No relevance** or **Removed**. Takes effect from the next daily collection; nothing to run.

## 2026-10-21 — Simpler tracker layout: CAPA logo, collapsible PAOs, filter dropdowns
- **CAPA logo** at the top left (also on the Ask AI and Screenshots pages), with your account, Password and Sign out on the right.
- **Second row:** Weekly brief, Screenshots (OCR), Ask AI, Import, Admin - and the search box on the right.
- **Filters are now one tidy row:** Period, Show, **Scan type** and **News type** (the two rows of tick boxes became two dropdown menus, each with All / None), Refresh, then Expand all and Export CSV on the right. A dropdown turns green and says e.g. "3 of 6" when you've narrowed it, so a hidden filter is easy to spot. "Include first-scan links" now lives inside Scan type.
- **Every PAO collapses into one header row** showing its health dot, how many items are left to review, and how many items it has. Click to open. Whatever you open stays open while you tag. **Expand all / Collapse all** does them all at once. While you search, every PAO with a match opens automatically.
- The left sidebar and the "Jump to PAO" list are gone - the collapsed list now does that job.
Website-only change: nothing to run or redeploy.

## 2026-10-21 — Relevance becomes High / Medium / Low / No relevance; "Opportunity to comment"; realistic AI suggestions
**Why:** CAPA is regional. "Regional vs Country-specific vs PAO-specific" was sorting items by *where*, when what matters is *how much it matters to CAPA* - and big regional themes like AI were ending up in the same bucket as one country's tax rules.

**What changed:**
- **The tag buttons are now High / Med / Low / No relevance.** Existing tags were converted automatically: Regional → High, PAO-specific → Medium, Country-specific → Low, Not relevant → No relevance. Re-tag anything that landed wrong.
- **Weekly brief:** new **Open for comment** section at the top, then **Key developments** (High items, by theme), then **Other updates** (Medium). Low and No relevance items stay in the tracker only. Untagged items are still considered, but the AI only promotes one to Key developments if it clearly matters region-wide.
- **New item type "Opportunity to comment"** (in the type dropdown, the type filter, the screenshot page and spreadsheet import) for consultations and exposure drafts.
- **Realism rules for AI suggestions**, used by both Ask AI and the brief's "Suggested CAPA actions": think regionally (no proposals built on one country's domestic issue); webinars, online workshops and online collaboration are fine; in-person events are a stretch and never more than a day; no summits; roundtables only as a topic for CAPA members' meetings, never for a sub-region; meetings with a PAO's leaders are fine but the AI lists *what to discuss* and how CAPA's network could tackle it together, not dates and logistics. Edit these in `collector/capa_context.py` (`CAPA_ACTION_RULES`).
- **Ask AI reads High items first, then Medium, then untagged** (skipping Low / No relevance) - 30 articles, slightly fewer than before, to keep room for the new rules within Groq's free limit.
- Filters: "High + Medium (brief material)", "High only", "Medium only", "Low only", "No relevance only". Anyone who had an old filter saved (e.g. "Country-specific only") is put back on the default.

**Needs:** `supabase/update-12.sql` (converts the tags), then redeploy Ask AI (`supabase functions deploy ask-ai --project-ref uipumuednycqjrkoacgm`). Run the SQL first - until then, tagging buttons on the site will be refused by the database.

## 2026-10-21 — Ask AI: clickable citations, sources list, tables; smarter article picking
Citation numbers in answers ([5], [2][5], [19, 33]) are now links to the actual article, and each answer has a **Sources** list (click to expand) showing every cited article's title, outlet and date - so any claim can be checked in one click. Tables in answers now display as proper tables instead of rows of | symbols. Also changed which 35 articles Ask AI reads: it now skips anything staff tagged **Not relevant** (as well as Removed items), and picks the newest by **publish date** rather than by when the monitor happened to find them, so an old story that surfaced late no longer crowds out real recent news. Needs a redeploy: `supabase functions deploy ask-ai --project-ref uipumuednycqjrkoacgm`.

## 2026-10-21 — Fix: Ask AI answers stopping mid-sentence
Two causes. (1) The AI models "think" before writing, and that thinking used the same length allowance as the answer - so on big questions the allowance ran out partway through. The allowance is bigger now, the models are told to keep thinking brief, and if an answer is ever still cut short it now says so ("reply continue for the rest") instead of just stopping. (2) We were sending far more text than Groq's free tier accepts per minute (it caps question + answer combined), so Groq was likely refusing every question and the backup providers were answering. Ask AI now reads the 35 most recent items for the PAO with short excerpts - enough for its purpose, and small enough for Groq. A second Groq model was added as the next fallback, so Gemini's small daily quota is a last resort. Each answer now shows which AI model replied ("answered by …"). Needs a redeploy: `supabase functions deploy ask-ai --project-ref uipumuednycqjrkoacgm`.

## 2026-10-21 — Fix: Ask AI stuck on "Asking…" forever
If one AI provider stalled, Ask AI waited on it indefinitely - one test sat on "Asking…" for 5+ minutes. Now each provider gets 30 seconds before the next one is tried, the whole attempt stops well within Supabase's time limit, and the page itself gives up after 2 minutes with a clear "try again" message. The main Groq model is also told to keep its behind-the-scenes "thinking" short, which makes it faster. Failures are now written to the function's log (Supabase → Edge Functions → ask-ai → Logs) so problems can be diagnosed. Needs a redeploy: `supabase functions deploy ask-ai --project-ref uipumuednycqjrkoacgm`.

## 2026-10-21 — Fix: Ask AI answers cut off and showing ### / ** symbols
Long answers (several collaboration recommendations) were being squashed into a fixed-height chat box, so they looked like they stopped mid-sentence. The conversation now grows with the page, and each new answer scrolls into view from its first line. Answers also now display properly formatted - headings, bullet points, numbered lists, dividers, bold - instead of the raw formatting symbols the AI writes. Website-only change: no redeploy or database step.

## 2026-10-21 — Fix: Ask AI "Failed to send a request to the Edge Function"
The first live test failed because the website and Supabase sit on different web addresses, and browsers block a page from calling another address unless that address says "yes, you're allowed" (called CORS). The Ask AI function never said yes, so every question was blocked before it left the browser. It now answers that check. Also: if something else goes wrong (e.g. all AI providers busy), the page now shows the actual reason instead of a generic error. Needs a redeploy: `supabase functions deploy ask-ai` (no database change).

## 2026-10-21 — Ask AI: real-time Q&A about a PAO
New page (**Ask AI**, needs the new permission of the same name) where staff pick a PAO and ask it questions, e.g. "what are possible routes of collaboration with this PAO?" Unlike everything else in the monitor, this answers live in a few seconds rather than on a schedule - it's the system's first real-time feature, built as a Supabase Edge Function so it reuses the same sign-in and roles as the rest of the site, never exposes AI keys to the browser, and stays on free usage. Answers are grounded only in that PAO's collected items (it has no ability to browse the web) and cite every claim like the weekly brief does. Follows the collaboration-assessment guidelines the team provided - realistic, evidence-based opportunities, not generic suggestions. Needs `supabase/update-11.sql` plus a one-off Edge Function deploy (see README "Ask AI setup"). Architecture decision recorded at `_bmad-output/planning-artifacts/architecture/ask-ai-architecture.md`.

## 2026-10-20 — Remove and restore items, automatic clean-up
Added a **Remove** link on each item (red, needs the new "Remove items" permission) that hides it everywhere - tracker, brief, exports. **Show > Removed** lists what's removed, with a **Restore** link. Every daily run also deletes old clutter on its own: removed items after 90 days, untagged/Not relevant items after 12 months. Anything tagged, or cited in a brief, is kept forever. A deleted item is remembered so it never gets collected again. Needs `supabase/update-10.sql`.

## 2026-10-20 — Two new categories: Insights & trends, Research & surveys
Added to the Category suggestion list, for interview/opinion/trend pieces and for survey findings a PAO gave to the press without publishing a full paper. No database change needed.

## 2026-10-20 — PAO-specific relevance tag
Added a fourth relevance option, between Country-specific and Not relevant, for news about a PAO itself (its own events, council, exams, CPD, awards). These items get their own "PAO updates" section in the weekly brief, after Country updates. Needs `supabase/update-9.sql`.

## 2026-10-20 — Move an item to a different PAO
Added a "Move to another PAO" link on each item, for when Google News (or another source) filed a story under the wrong organisation. The move sticks - the daily collection never undoes it. Needs `supabase/update-9.sql`.

## 2026-10-19 — Custom roles with per-role permissions
Replaced the fixed Team/Viewer roles with roles admins can create and configure themselves. Admins tick which of 7 permissions each role has (tag items, add items, edit/approve/send briefs, manage the mailing list, manage members). Admin always has everything. Needs `supabase/update-8.sql`.

## 2026-10-19 — Relevance: Regional / Country-specific / Not relevant
Replaced the old Relevant/Not relevant pair with three options, so staff can separate "matters across the region" from "only matters in one country." Country-specific items get their own section in the brief.

## 2026-10-19 — Newsletter / article item type
Added a fourth item type so magazine-style pieces (e.g. CPA Australia's INTHEBLACK) aren't miscounted as plain News.

## 2026-10-19 — Brief only uses items published in the week; OCR date fixes
The weekly brief no longer includes old news that was simply *found* during the week (e.g. a June leadership change surfacing in October). OCR screenshots can now have a date set once and applied to a whole batch.

## 2026-10-19 — Send job skips quietly until set up
The brief-sending job no longer fails loudly if `update-6.sql` (brief sending) hasn't been run yet - it just waits.

---
*Earlier changes (collector, AI fallback chain, auth, admin tab, mailing list, brief approval flow) predate this log; see `README.md` and git history for those.*
