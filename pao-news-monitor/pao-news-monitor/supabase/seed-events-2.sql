-- PAO News Monitor - second batch of events for the Events tab (10 events)
-- Run supabase/update-25.sql first (and update-26.sql), then paste this whole file into Supabase > SQL Editor > New query and press Run.
-- Safe to run more than once: an event that is already there (same organisation, name and first day) is left alone,
-- so anything you have edited on the Events tab is not overwritten. An organisation that isn't in your member list is skipped.
--
-- Found in the 9 Dec 2026 wider search (see the project's events scan note). Every date below comes from the organiser's own page
-- or a news report of it. status 'provisional' = the month (or the date itself) is not firm yet, so the event shows with a dashed
-- outline until someone checks it. When a month only is known, the first of the month is a placeholder.
--
-- Not listed because no date has been published yet: PAFA Africa Congress of Accountants 2027 (Dakar), IFAC Connect 2027,
-- IESBA Ethics and Independence Conference, the IFAC / IESBA / IAASB multistakeholder summit (planned Q4 2026 or Q1 2027).

insert into public.pao_events (pao_id, title, start_date, end_date, city, country, url, status, notes, source)
select v.pao_id, v.title, v.start_date, v.end_date, v.city, v.country, v.url, v.status, v.notes, 'seed'
from (values
  ('ipa', 'Victoria Conference 2027', '2027-03-11'::date, '2027-03-12'::date, 'Chirnside Park', 'Australia', 'https://www.publicaccountants.org.au/education-events/events/conferences/victoria-conference-2027/', 'confirmed', 'Yarra Valley Lodge, Chirnside Park, Victoria.'),
  ('ipa', 'National Congress 2027', '2027-11-17'::date, '2027-11-19'::date, 'Hobart', 'Australia', 'https://www.publicaccountants.org.au/national-congress/', 'confirmed', 'Wrest Point, Hobart, Tasmania. Deposits are open.'),
  ('aicpa', 'AICPA & CIMA ENGAGE Asia 2027', '2027-08-01'::date, null::date, null, 'Malaysia', 'https://www.aicpa-cima.com/news/article/aicpa-and-cimas-first-ever-chinas-engage-asia-conference-2026-concludes-the-future-of-accounting-and-finance-will-be-defined-by-trust-talent-and-human-judgement', 'provisional', 'August 2027 in Malaysia. The days and the city have not been published, so the first of August is a placeholder.'),
  ('aicpa', 'AICPA & CIMA CFO Conference 2027', '2027-04-26'::date, '2027-04-28'::date, 'Nashville', 'United States', 'https://www.aicpa-cima.com/cpe-learning/conference/aicpa-cfo-conference', 'confirmed', 'Omni Nashville, also online. A US industry event, so of lower relevance to CAPA.'),
  ('icai', 'ICAI Global Summit (Kolkata)', '2026-12-19'::date, null::date, 'Kolkata', 'India', 'https://global.icai.org/global-summit.html', 'confirmed', 'Part of ICAI''s India-only Global Summit series for global capability centres. Check the ICAI page: its sources do not all agree.'),
  ('icai', 'ICAI Global Summit (Pune)', '2027-01-19'::date, '2027-01-21'::date, 'Pune', 'India', 'https://global.icai.org/global-summit.html', 'provisional', 'Dates as shown on global.icai.org. An ICAI press release from July 2026 says Chennai in January 2027, so check which city and days are right.'),
  ('afrosai-e', 'AFROSAI-E Governing Board Meeting 2027', '2027-05-01'::date, null::date, null, 'Ethiopia', 'https://afrosai-e.org.za/articles/highlights-from-the-afrosai-e-2026-governing-board-meeting-and-strategic-review/', 'provisional', 'May 2027, hosted by the Supreme Audit Institution of Ethiopia. The days have not been published, so the first of May is a placeholder.'),
  ('iasb', 'IASB Research Forum 2027', '2027-11-11'::date, '2027-11-12'::date, 'Singapore', 'Singapore', 'https://www.ifrs.org/content/ifrs/home/news-and-events/news/2026/10/iasb-research-forum-2027-call-for-papers.html', 'confirmed', 'An academic forum held with Meditari Accountancy Research at Singapore Management University, in person only. Paper submissions run from 1 Dec 2026 to 15 Jun 2027.'),
  ('iasb', 'World Standard-setters Conference 2027', '2027-10-01'::date, null::date, null, null, 'https://www.ifrs.org/news-and-events/news/2026/10/2026-world-standard-setters-conference/', 'provisional', 'IFRS Foundation conference for national standard-setters, by invitation. October 2027; the days and city have not been published, so the first of October is a placeholder. The 2026 edition was in London.'),
  ('ipsasb', 'IPSASB Research Forum 2027', '2027-06-25'::date, null::date, null, null, 'https://www.ipsasb.org/academic-advisory-group', 'confirmed', 'An academic forum co-hosted with the CIGAR Network. The venue has not been published (the 2026 edition was in Valletta, Malta).')
) as v(pao_id, title, start_date, end_date, city, country, url, status, notes)
join public.paos p on p.id = v.pao_id
on conflict (pao_id, title, start_date) do nothing;
