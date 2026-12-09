-- PAO News Monitor - starter list for the Events tab
-- Run supabase/update-25.sql first, then paste this whole file into Supabase > SQL Editor > New query and press Run.
-- Safe to run more than once: an event that is already there (same organisation, name and first day) is left alone,
-- so anything you have edited on the Events tab is not overwritten. An organisation that isn't in your member list is skipped.
--
-- Only the biggest flagship conferences, congresses and summits are listed. Workshops, webinars and CPD seminars are not.
-- Every date below was checked against the organiser's own page, or a news report of it, in December 2026.
--   status 'provisional' = the organiser has announced the month but not the days. The first of the month is a placeholder
--   and the event shows with a dashed outline until someone edits it.
-- Dates move. Check the link before booking travel, and keep this list up to date from the Events tab.
--
-- Not listed because no month or date has been published yet (add them from the Events tab when they are):
--   INTOSAI INCOSAI XXVI (Bali, 2028)   PAFA Africa Congress of Accountants 2027 (Dakar)   AFA conference 2027 (Indonesia chairs AFA 2026-27)
--   ICAEW Annual Conference 2027        CA Sri Lanka National Conference 2027              CSOEC Congres 2027

insert into public.pao_events (pao_id, title, start_date, end_date, city, country, url, status, notes, source)
select v.pao_id, v.title, v.start_date, v.end_date, v.city, v.country, v.url, v.status, v.notes, 'seed'
from (values
  ('ifac', 'World Congress of Accountants 2026', '2026-11-17'::date, '2026-11-19'::date, 'Seoul', 'South Korea', 'https://www.ifac.org/wcoa', 'confirmed', 'Co-hosted by IFAC and KICPA. In-person by invitation; virtual attendance was open. WCOA is now held every two years.'),
  ('ifac', 'World Congress of Accountants 2028', '2028-11-01'::date, null::date, 'Cape Town', 'South Africa', 'https://www.ifac.org/news-events/2026-05/ifac-and-saica-co-host-2028-world-congress-accountants-cape-town-south-africa', 'provisional', 'Announced for November 2028, co-hosted with SAICA. The exact days are not published yet, so 1 November is a placeholder.'),
  ('icai', 'World Forum of Accountants (WOFA) 2026', '2026-12-16'::date, '2026-12-18'::date, 'Visakhapatnam', 'India', 'https://wofa.icai.org/faq', 'confirmed', 'Dates and venue as shown on the official WOFA site (About and FAQ pages). The earlier edition, WOFA 2.0, was held 30 Jan to 1 Feb 2026 in Greater Noida.'),
  ('icai', 'World Forum of Accountants (WOFA) 2.0', '2026-01-30'::date, '2026-02-01'::date, 'Greater Noida', 'India', 'https://wofa.icai.org/', 'confirmed', 'Held at India Expo Centre & Mart. Theme: Nation Building to Global Collaboration.'),
  ('icmai', 'Global Cost and Management Accountants Convention (GCMAC) 2027', '2027-02-12'::date, '2027-02-14'::date, 'New Delhi', 'India', 'https://www.icmai.in/Home/Event/225', 'confirmed', 'Venue: The Ashok, Delhi.'),
  ('icmai', 'National Cost and Management Accountants'' Convention (NCMAC) 2026', '2026-01-09'::date, '2026-01-11'::date, 'Coimbatore', 'India', 'https://icmai.in/NCMAC-2026/Welcome-Message.php', 'confirmed', '63rd NCMAC, held at Merlis Hotel.'),
  ('adb', 'ADB Annual Meeting 2027 (60th)', '2027-05-02'::date, '2027-05-05'::date, 'Aichi-Nagoya', 'Japan', 'https://www.adb.org/news/japan-host-60th-adb-annual-meeting-2027', 'confirmed', 'Board of Governors resolution No. 435. Marks ADB''s 60th anniversary.'),
  ('mia', 'MIA International Accountants Conference 2027', '2027-05-24'::date, '2027-05-25'::date, 'Kuala Lumpur', 'Malaysia', 'https://miaconference.mia.org.my/', 'confirmed', 'Kuala Lumpur Convention Centre. Registration opens 1 December 2026.'),
  ('mia', 'MIA International Accountants Conference 2026', '2026-06-09'::date, '2026-06-10'::date, 'Kuala Lumpur', 'Malaysia', 'https://miaconference.mia.org.my/mia-international-accountants-conference-2026/', 'confirmed', 'Kuala Lumpur Convention Centre. Theme: Future-Ready, Value-Driven, Trust-Centred.'),
  ('aicpa', 'AICPA & CIMA ENGAGE 2027', '2027-06-07'::date, '2027-06-10'::date, 'Las Vegas', 'United States', 'https://aicpaengage.com/', 'confirmed', 'ARIA Resort & Casino, also live online.'),
  ('aicpa', 'AICPA & CIMA ENGAGE 2026', '2026-06-08'::date, '2026-06-11'::date, 'Las Vegas', 'United States', 'https://aicpaengage.com/', 'confirmed', 'ARIA Resort & Casino.'),
  ('iasb', 'IFRS Foundation Conference 2027', '2027-06-01'::date, null::date, 'London', 'United Kingdom', 'https://informaconnect.com/ifrs-foundation/', 'provisional', 'The Foundation says June 2027, in London or online. Exact days are not published yet, so 1 June is a placeholder (the 2026 edition was 29-30 June).'),
  ('iasb', 'IFRS Foundation Conference 2026', '2026-06-29'::date, '2026-06-30'::date, 'London', 'United Kingdom', 'https://informaconnect.com/ifrs-foundation/', 'confirmed', 'Leonardo Royal Tower Bridge, London, or online.'),
  ('asosai', 'ASOSAI 17th Assembly', '2027-09-12'::date, '2027-09-16'::date, 'Jeddah', 'Saudi Arabia', 'https://www.okaz.com.sa/local/na/2265737', 'confirmed', 'Hosted by the General Court of Audit of Saudi Arabia. Dates are from Saudi press coverage; confirm on the ASOSAI site.'),
  ('wbg', 'IMF-World Bank Spring Meetings 2027', '2027-04-12'::date, '2027-04-18'::date, 'Washington, D.C.', 'United States', 'https://www.worldbank.org/en/meetings/splash/about', 'confirmed', 'Future meeting dates as listed by the World Bank Group.'),
  ('wbg', 'IMF-World Bank Annual Meetings 2027', '2027-10-04'::date, '2027-10-09'::date, 'Washington, D.C.', 'United States', 'https://www.worldbank.org/en/meetings/splash/about', 'confirmed', 'Future meeting dates as listed by the World Bank Group.'),
  ('wbg', 'IMF-World Bank Annual Meetings 2026', '2026-10-12'::date, '2026-10-18'::date, 'Bangkok', 'Thailand', 'https://www.worldbank.org/en/meetings/splash/annual', 'confirmed', 'Queen Sirikit National Convention Center.'),
  ('cpa-australia', 'CPA Congress 2027', '2027-10-01'::date, null::date, 'Sydney', 'Australia', 'https://www.cpaaustralia.com.au/about-us/sponsorship', 'provisional', 'CPA Australia lists it for October 2027 at the Sydney International Convention Centre. Exact days are not published yet, so 1 October is a placeholder.'),
  ('cpa-australia', 'CPA Congress 2026', '2026-10-20'::date, '2026-10-22'::date, 'Melbourne', 'Australia', 'https://www.cpaaustralia.com.au/training-and-events/cpa-congress', 'confirmed', 'Also run in Hong Kong (29 Oct) and Kuala Lumpur (5 Nov), and virtually.'),
  ('icaew', 'ICAEW Annual Conference 2026', '2026-10-16'::date, null::date, 'London', 'United Kingdom', 'https://www.icaew.com/learning-and-development/events/icaew-annual-conference', 'confirmed', 'InterContinental London The O2.'),
  ('isca', 'ISCA Conference 2026', '2026-11-11'::date, null::date, 'Singapore', 'Singapore', 'https://iscaconference.isca.org.sg/faqs/', 'confirmed', 'Sands Expo & Convention Centre.'),
  ('ca-sri-lanka', 'National Conference of Chartered Accountants 2026 (47th)', '2026-10-07'::date, '2026-10-09'::date, 'Colombo', 'Sri Lanka', 'https://www.dailymirror.lk/business/CA-Sri-Lankas-flagship-National-Conference-returns-this-October/215-348094', 'confirmed', 'Monarch Imperial, Sri Jayewardenepura Kotte. Theme: FUSION.'),
  ('cmasl', 'National Management Accounting Conference 2026', '2026-07-20'::date, '2026-07-21'::date, 'Colombo', 'Sri Lanka', 'https://www.ft.lk/business/CMA-Sri-Lanka-National-Management-Accounting-Conference-2026-kicks-off/34-794857', 'confirmed', 'Cinnamon Life, Colombo.'),
  ('picpa', 'PICPA Annual National Convention 2026', '2026-11-18'::date, '2026-11-21'::date, 'Iloilo City', 'Philippines', 'https://usa.edu.ph/augustinians-assume-key-leadership-posts-in-picpa-2026-2027/', 'confirmed', 'Iloilo Convention Center. About 3,500 CPAs expected.'),
  ('safa', 'SAFA International Conference 2026', '2026-11-28'::date, null::date, 'Dhaka', 'Bangladesh', 'https://www.bssnews.net/news/451107', 'confirmed', 'Hosted by ICAB at Radisson Blu Water Garden. An earlier press briefing had announced 17 January 2026 at Le Meridien.'),
  ('iaa', 'XI Cumbre de las Americas 2026', '2026-10-27'::date, '2026-10-29'::date, 'San Salvador', 'El Salvador', 'https://cfc.org.br/internacional/xi-cumbre-de-las-americas-2026-reunira-liderancas-da-contabilidade-mundial-em-el-salvador/', 'confirmed', 'Hilton San Salvador, hosted by ISCP. The XII Cumbre is planned for Costa Rica in 2028.'),
  ('csoec', '81e Congres de l''Ordre des experts-comptables', '2026-09-16'::date, '2026-09-18'::date, 'Paris', 'France', 'https://www.maxcompta.com/blogs/actualites/congres-ordre-experts-comptables-2026-annonces', 'confirmed', 'Paris Expo Porte de Versailles. The congress is annual and moves city each year.'),
  ('pasai', 'PASAI 27th Congress', '2026-08-25'::date, '2026-08-27'::date, 'Aiwo', 'Nauru', 'https://www.pasai.org/news-blog/2026/8/31/27th-pasai-congress-communiqu', 'confirmed', 'Hosted by the Audit Office of Naoero (Nauru).')
) as v(pao_id, title, start_date, end_date, city, country, url, status, notes)
join public.paos p on p.id = v.pao_id
on conflict (pao_id, title, start_date) do nothing;
