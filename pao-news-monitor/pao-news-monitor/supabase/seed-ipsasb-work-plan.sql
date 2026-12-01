-- IPSASB work plan: the projects on https://www.ipsasb.org/consultations-projects
-- Paste this whole file into Supabase > SQL Editor > New query and press Run. Run supabase/update-23.sql and
-- seed-stakeholder-projects.sql first. Safe to run more than once.
--
-- The list comes from the IPSASB project pages, the ED 97 and Consultation Paper pages, the March 2026 work program and the
-- agenda of Meeting 47 (8-10 Dec 2026, Manila). 14 projects: 6 from the first import get the new stage, dates and a link (unless
-- you edited them by hand), and 8 are new. Only dates that are a real day are on the calendar (the Presentation of Financial
-- Statements consultation, the ED 97 comment period, the two effective dates, the December board meeting); "Q4 2026", "early 2027"
-- and so on stay in the description. Not touched: IPSAS 51 Tangible Natural Resources Held for Conservation (no new information).
-- Not added: the IPSASB Application Group, the Financial Reporting Implementation Forum and the Academic Advisory Group (standing groups).
-- The December board meeting is added once per project on its agenda, so the calendar folds them into one bar.

insert into public.std_projects (id, pao_id, title, description, url, status, source, created_by)
select v.id, 'ipsasb', v.title, v.description, v.url, 'active', 'manual', 'import: IPSASB work plan'
from (values
  ('ipsasb-presentation-of-financial-statements-e853', 'Presentation of Financial Statements (new IPSAS to replace IPSAS 1)', 'Stage: Consultation Paper with an illustrative Exposure Draft - comments closed 14 Sep 2026, now considering comments (Oct 2026 to Sep 2027) · Next milestone: Exposure Draft late 2027 or early 2028; final standard late 2028 · Notes: discussed again at the Dec 2026 board meeting', 'https://www.ipsasb.org/consultations-projects/presentation-financial-statements'),
  ('ipsasb-climate-related-disclosures-public-polic-a7a1', 'Climate-related Disclosures (public policy outcomes)', 'Stage: Considering comments (Phase 2 - a separate standard on the climate-related outcomes of public policies) · Next milestone: Final approval expected Dec 2026 per the March 2026 work program - check the outcome of the Dec meeting · Notes: SRS 1 Climate-related Disclosures was published Jan 2026', 'https://www.ipsasb.org/consultations-projects/climate-related-disclosures-public-policy-outcomes'),
  ('ipsasb-work-program-consultation-b783', 'Work Program Consultation', 'Stage: Completed - the Work Program was approved at the Sep 2026 meeting and the Consultation Summary was issued in Nov 2026 · Notes: consultation closed 4 May 2026', 'https://www.ipsasb.org/consultations-projects/work-program-consultation'),
  ('ipsasb-ed-94-linkages-with-gfs-manual-2014-amen-599e', 'Linkages Between IPSAS Standards and the GFS Manual 2014 (amends IPSAS 22, ED 94)', 'Stage: Final pronouncement approved at the Sep 2026 meeting (the March 2026 work program had Dec 2026) · Notes: ED 94 comments closed 22 Jun 2026; the effective date is not stated on the project page', 'https://www.ipsasb.org/consultations-projects/strengthening-linkages-between-ipsas-standards-and-gfsm'),
  ('ipsasb-ed-95-improvements-to-ipsas-vol-10-673f', 'Improvements to IPSAS Accounting Standards - Volume 10 (ED 95)', 'Stage: Approved at the Sep 2026 meeting · Notes: ED 95 comments closed 30 Jun 2026; the effective date is not stated on the project page', 'https://www.ipsasb.org/consultations-projects/improvements-ipsas-accounting-standards-volume-10'),
  ('ipsasb-ed-96-definition-of-an-operation-and-acq-f7b0', 'Definition of an Operation and Acquired Liabilities (amends IPSAS 40, ED 96)', 'Stage: Approved at the Sep 2026 meeting (due process checklist Oct 2026) · Notes: ED 96 comments closed 30 Jun 2026; the effective date is not stated', 'https://www.ipsasb.org/publications/exposure-draft-ed-96-definition-operation-and-recognition-acquired-liabilities-and-contingent'),
  ('ipsasb-improvements-to-ipsas-accounting-standar-c1c6', 'Improvements to IPSAS Accounting Standards - Volume 11', 'Stage: Exposure Draft development (Jun 2026 to Mar 2027) · Next milestone: ED approval expected Mar 2027, out for comment Apr to Jun 2027, final approval expected Sep 2027 · Notes: covers the improvements approved during 2026; the board papers include proposed amendments on a hyperinflationary presentation currency and on disclosures about uncertainties', 'https://www.ipsasb.org/consultations-projects/improvements-ipsas-accounting-standards-volume-11'),
  ('ipsasb-making-materiality-judgements-phase-2-ip-b989', 'Making Materiality Judgements - Phase 2 (IPSAS Practice Statement, ED 97)', 'Stage: Considering comments (Sep to Dec 2026) on ED 97, non-authoritative guidance aligned with IFRS Practice Statement 2 · Next milestone: Approval planned Dec 2026 per the project page (the March 2026 work program said Mar 2027) · Notes: ED 97 comments closed 28 Aug 2026', 'https://www.ipsasb.org/consultations-projects/making-materiality-judgements-phase-2'),
  ('ipsasb-measurement-application-of-current-opera-fc00', 'Measurement - Application of Current Operational Value (amendments from IPSAS 46)', 'Stage: Final pronouncement approved Aug 2025 (Amendments to IPSAS Standards as a Result of the Application of IPSAS 46, Measurement) · Effective: Periods beginning on or after 1 Jan 2028', 'https://www.ipsasb.org/consultations-projects/measurement-application-current-operational-value'),
  ('ipsasb-measurement-current-operational-value-in-fe08', 'Measurement - Current Operational Value in IPSAS 31 (Intangible Assets)', 'Stage: Final pronouncement approved at the Sep 2026 meeting (Application of Current Operational Value to Intangible Assets, amendments to IPSAS 31 and IPSAS 46) · Effective: Periods beginning on or after 1 Jan 2029', 'https://www.ipsasb.org/consultations-projects/measurement-application-current-operational-value-ipsas-31-0'),
  ('ipsasb-international-statistical-standards-f4f4', 'International Statistical Standards', 'Stage: Ongoing - keeping IPSAS aligned with Government Finance Statistics as the 2025 SNA, BPM7 and the update of the GFSM 2014 come through · Notes: IPSAS-GFSM Alignment Dashboard published May 2025; no dates set', 'https://www.ipsasb.org/consultations-projects/international-statistical-standards'),
  ('ipsasb-next-strategy-8310', 'Next Strategy', 'Stage: Exposure Draft development (Sep to Dec 2026) - the IPSASB set its vision for the next Strategy in Sep 2026 · Next milestone: Board approval of the Strategy Consultation at the Dec 2026 meeting; proposed strategy published for comment in early 2027 · Notes: comment deadline and final approval not announced', 'https://www.ipsasb.org/consultations-projects/next-strategy'),
  ('ipsasb-post-implementation-review-of-ipsas-35-c-147a', 'Post-implementation review of IPSAS 35 (Consolidated Financial Statements)', 'Stage: On the agenda of the Dec 2026 board meeting (item 9) · Notes: no project page yet; scope and timing are not published', 'https://www.ipsasb.org/meetings/ipsasb-meeting-47'),
  ('ipsasb-intangibles-b14e', 'Intangibles', 'Stage: Update on the agenda of the Dec 2026 board meeting (item 8) · Notes: no project page yet; scope and timing are not published', 'https://www.ipsasb.org/meetings/ipsasb-meeting-47')
) as v(id, title, description, url)
where exists (select 1 from public.paos p where p.id = 'ipsasb')
on conflict (id) do update
   set title       = case when std_projects.created_by like 'import:%' then excluded.title else std_projects.title end,
       description = case when std_projects.created_by like 'import:%' then excluded.description else std_projects.description end,
       url         = coalesce(std_projects.url, excluded.url),
       updated_at  = now();

insert into public.std_events (project_id, type, title, start_date, end_date, url, notes, source, created_by)
select v.project_id, v.type, v.title, v.start_date::date, v.end_date::date, v.url, v.notes, 'manual', 'import: IPSASB work plan'
from (values
  ('ipsasb-presentation-of-financial-statements-e853', 'call_for_comments', 'Consultation Paper: comment period', '2026-04-27', '2026-09-14', 'https://www.ipsasb.org/publications/consultation-paper-presentation-financial-statements', 'Published 27 Apr 2026; 120-day comment period.'),
  ('ipsasb-making-materiality-judgements-phase-2-ip-b989', 'exposure_draft', 'ED 97: comment period', '2026-04-30', '2026-08-28', 'https://www.ipsasb.org/publications/exposure-draft-ed-97-ipsas-practice-statement-making-materiality-judgments', 'Published 30 Apr 2026.'),
  ('ipsasb-measurement-application-of-current-opera-fc00', 'implementation', 'Effective for periods beginning on or after', '2028-01-01', null, 'https://www.ipsasb.org/publications/amendments-ipsas-standards-result-application-ipsas-46-measurement', null),
  ('ipsasb-measurement-current-operational-value-in-fe08', 'implementation', 'Effective for periods beginning on or after', '2029-01-01', null, 'https://www.ipsasb.org/consultations-projects/measurement-application-current-operational-value-ipsas-31-0', null),
  ('ipsasb-presentation-of-financial-statements-e853', 'meeting', 'IPSASB board meeting: Presentation of Financial Statements', '2026-12-08', '2026-12-10', 'https://www.ipsasb.org/meetings/ipsasb-meeting-47', 'Manila (Meeting 47), agenda item 10.'),
  ('ipsasb-climate-related-disclosures-public-polic-a7a1', 'meeting', 'IPSASB board meeting: Climate-related Disclosures (public policy outcomes)', '2026-12-08', '2026-12-10', 'https://www.ipsasb.org/meetings/ipsasb-meeting-47', 'Manila (Meeting 47), agenda item 6.'),
  ('ipsasb-improvements-to-ipsas-accounting-standar-c1c6', 'meeting', 'IPSASB board meeting: Improvements to IPSAS', '2026-12-08', '2026-12-10', 'https://www.ipsasb.org/meetings/ipsasb-meeting-47', 'Manila (Meeting 47), agenda item 7.'),
  ('ipsasb-making-materiality-judgements-phase-2-ip-b989', 'meeting', 'IPSASB board meeting: Making Materiality Judgments', '2026-12-08', '2026-12-10', 'https://www.ipsasb.org/meetings/ipsasb-meeting-47', 'Manila (Meeting 47), agenda item 11.'),
  ('ipsasb-next-strategy-8310', 'meeting', 'IPSASB board meeting: Next Strategy Consultation', '2026-12-08', '2026-12-10', 'https://www.ipsasb.org/_flysystem/azure-private/2026-11/3.A%20-%20Next%20Strategy%20Consultation.pdf', 'Manila (Meeting 47), agenda item 3. Board paper linked; the IPSASB is aiming to approve the consultation.'),
  ('ipsasb-intangibles-b14e', 'meeting', 'IPSASB board meeting: Intangibles update', '2026-12-08', '2026-12-10', 'https://www.ipsasb.org/meetings/ipsasb-meeting-47', 'Manila (Meeting 47), agenda item 8.'),
  ('ipsasb-post-implementation-review-of-ipsas-35-c-147a', 'meeting', 'IPSASB board meeting: Post-implementation review of IPSAS 35', '2026-12-08', '2026-12-10', 'https://www.ipsasb.org/meetings/ipsasb-meeting-47', 'Manila (Meeting 47), agenda item 9.')
) as v(project_id, type, title, start_date, end_date, url, notes)
where exists (select 1 from public.std_projects p where p.id = v.project_id)
on conflict (project_id, type, start_date, (coalesce(end_date, start_date))) do update
   set url = coalesce(std_events.url, excluded.url);

-- check: IPSASB projects and dates now in the tracker
select (select count(*) from public.std_projects where pao_id = 'ipsasb') as ipsasb_projects,
       (select count(*) from public.std_events e join public.std_projects p on p.id = e.project_id where p.pao_id = 'ipsasb') as ipsasb_dates;
