-- IESBA work plan: the projects and dates on https://www.ethicsboard.org/consultations-projects
-- (work plan section and the open and upcoming consultations). Paste this whole file into Supabase > SQL Editor >
-- New query and press Run. Run supabase/update-23.sql and seed-stakeholder-projects.sql first. Safe to run more than once.
--
-- 13 projects and initiatives, each with a link to its IESBA page and its stage, next milestone and notes in the
-- description. Only dates the IESBA gives as a real day are on the calendar: the survey periods and the
-- 7-10 Dec 2026 board meeting in New York, with a link to the paper for each item. Month-only dates stay in the description.
-- Three rows from the first import (NOCLAR PIR, Restructured Code PIR, 2028-2031 Strategy and Work Plan) get the new stage
-- text and link, unless you have edited them by hand.

insert into public.std_projects (id, pao_id, title, description, url, status, source, created_by)
select v.id, 'iesba', v.title, v.description, v.url, 'active', 'manual', 'import: IESBA work plan'
from (values
  ('iesba-firm-culture-and-governance-fef4', 'Firm Culture and Governance', 'Stage: Exposure Draft development (third-read draft of the proposed provisions at the Dec 2026 meeting) · Next milestone: Approve the Exposure Draft at the Dec 2026 meeting, if the Board agrees · Notes: joint guidance on how the provisions interact with ISQM 1 is being drafted with the IAASB', 'https://www.ethicsboard.org/consultations-projects/firm-culture-and-governance'),
  ('iesba-restructured-code-post-implementation-re-18e0', 'Restructured Code post-implementation review', 'Stage: Analysis of survey responses done (Sep 2026); near-term recommendations accepted · Next milestone: Project team final report and action plan at the Dec 2026 meeting · Notes: survey ran Apr to Jul 2026; the Code is already in force', 'https://www.ethicsboard.org/consultations-projects/post-implementation-review-pir-restructured-code'),
  ('iesba-noclar-post-implementation-review-e1d9', 'NOCLAR post-implementation review', 'Stage: Information gathering (survey released Apr 2026) · Next milestone: Analysis of responses considered at the Dec 2026 meeting', 'https://www.ethicsboard.org/consultations-projects/post-implementation-review-pir-non-compliance-laws-and-regulations-noclar-standard'),
  ('iesba-private-equity-and-other-external-invest-11d4', 'Private Equity and Other External Investments (joint with IAASB)', 'Stage: Information gathering (Phase 1); joint IESBA-IAASB Action Plan being developed · Next milestone: Update on themes and the Action Plan at the Dec 2026 meeting · Notes: IESBA Staff Alert on private equity in accounting firms, Jul 2025', 'https://www.ethicsboard.org/consultations-projects/private-equity-other-external-investments'),
  ('iesba-role-of-chief-financial-officers-cfos-c002', 'Role of Chief Financial Officers (CFOs)', 'Stage: Phase 1 complete (final report and recommendations accepted Sep 2026) · Next milestone: Report on the non-authoritative material pilot test at the Dec 2026 meeting', 'https://www.ethicsboard.org/consultations-projects/role-chief-financial-officers-cfos'),
  ('iesba-adoption-and-implementation-a-i-working--019c', 'Adoption and Implementation (A&I) working group', 'Stage: Ongoing working group · Next milestone: Phase 2 terms of reference, 2027 A&I plan and the IESBA-CAPA Partnership Joint Statement of Intent (all drafts) at the Dec 2026 meeting', 'https://www.ethicsboard.org/consultations-projects/adoption-implementation'),
  ('iesba-collective-investment-vehicles-and-pensi-53ff', 'Collective Investment Vehicles and Pension Funds - auditor independence', 'Stage: Project team final report accepted Dec 2025; non-authoritative material still to be decided · Notes: the Sep 2026 project timetable says the work is on hold after a review of priorities and resources; consultation paper published Mar 2025', 'https://www.ethicsboard.org/consultations-projects/civs-pension-funds-and-investment-company-complexes'),
  ('iesba-independence-standards-for-sustainabilit-a6a0', 'Independence standards for sustainability assurance outside the scope of IESSA', 'Stage: Fact-finding complete · Decision (Jun 2026): no standard-setting project for now; developments are monitored through the IESSA Implementation Monitoring Advisory Group', 'https://www.ethicsboard.org/consultations-projects/independence-standards-sustainability-assurance-engagements-outside-scope-iessa'),
  ('iesba-2028-2031-strategy-and-work-plan-991f', '2028-2031 Strategy and Work Plan', 'Stage: Consultation paper in development - first-read draft at the Dec 2026 meeting · Notes: joint IAASB-IESBA stakeholder survey ran 21 Jan to 15 May 2026', 'https://www.ethicsboard.org/focus-areas/joint-stakeholder-survey-shaping-iaasb-and-iesba-strategies-2028-2031'),
  ('iesba-iesba-iaasb-coordination-8438', 'IESBA-IAASB Coordination', 'Stage: Ongoing · Notes: coordinates topics of mutual interest with the IAASB (March 2026: firm culture and governance, technology, post-implementation reviews, ISRE 2410 interoperability)', 'https://www.ethicsboard.org/consultations-projects/iesba-iaasb-coordination'),
  ('iesba-pie-rollout-and-iaasb-coordination-12b0', 'PIE - rollout and IAASB coordination', 'Stage: Ongoing - supporting adoption of the listed entity / public interest entity definitions · Next milestone: Post-implementation review of the PIE definition due to begin in 2027', 'https://www.ethicsboard.org/consultations-projects/pie-rollout-and-iaasb-coordination'),
  ('iesba-technology-working-group-d509', 'Technology Working Group', 'Stage: Ongoing · Next milestone: Draft targeted non-authoritative material on generative and agentic AI, agreement targeted for the Dec 2026 meeting · Notes: technology-related Code revisions already issued', 'https://www.ethicsboard.org/consultations-projects/technology-working-group'),
  ('iesba-trends-and-risk-committee-formerly-eioc-91f1', 'Trends and Risk Committee (formerly EIOC)', 'Stage: Ongoing · Next milestone: First Trends and Risk report considered at the Dec 2026 meeting', 'https://www.ethicsboard.org/consultations-projects/trends-and-risk-committee-formerly-eioc')
) as v(id, title, description, url)
where exists (select 1 from public.paos p where p.id = 'iesba')
on conflict (id) do update
   set title       = case when std_projects.created_by like 'import:%' then excluded.title else std_projects.title end,
       description = case when std_projects.created_by like 'import:%' then excluded.description else std_projects.description end,
       url         = coalesce(std_projects.url, excluded.url),
       updated_at  = now();

insert into public.std_events (project_id, type, title, start_date, end_date, url, notes, source, created_by)
select v.project_id, v.type, v.title, v.start_date::date, v.end_date::date, v.url, v.notes, 'manual', 'import: IESBA work plan'
from (values
  ('iesba-restructured-code-post-implementation-re-18e0', 'call_for_comments', 'Public survey', '2026-04-01', '2026-07-03', 'https://www.ethicsboard.org/survey-post-implementation-review-restructured-code', 'Dates as listed by IESBA on its consultations page.'),
  ('iesba-noclar-post-implementation-review-e1d9', 'call_for_comments', 'Public survey', '2026-04-01', '2026-07-30', 'https://www.ethicsboard.org/survey-post-implementation-review-noclar', 'Dates as listed by IESBA on its consultations page.'),
  ('iesba-role-of-chief-financial-officers-cfos-c002', 'call_for_comments', 'Role of CFOs survey', '2026-02-02', '2026-04-24', 'https://www.ethicsboard.org/consultations-projects/role-chief-financial-officers-cfos', 'Dates as listed by IESBA on its consultations page.'),
  ('iesba-2028-2031-strategy-and-work-plan-991f', 'call_for_comments', 'Joint IAASB-IESBA stakeholder survey', '2026-01-21', '2026-05-15', 'https://www.ethicsboard.org/focus-areas/joint-stakeholder-survey-shaping-iaasb-and-iesba-strategies-2028-2031', 'Shaping the IAASB and IESBA strategies for 2028-2031. Dates as listed by IESBA.'),
  ('iesba-firm-culture-and-governance-fef4', 'meeting', 'IESBA meeting (New York): Firm Culture and Governance', '2026-12-07', '2026-12-10', 'https://www.ethicsboard.org/_flysystem/azure-private/2026-11/Agenda%20Item%202A%20-%20Proposed%20FCG%20Provisions%20-%20Third%20Read%20Draft.pdf', 'Third-read draft of the proposed provisions; the Board may approve the Exposure Draft.'),
  ('iesba-2028-2031-strategy-and-work-plan-991f', 'meeting', 'IESBA meeting (New York): Strategy and Work Plan', '2026-12-07', '2026-12-10', 'https://www.ethicsboard.org/_flysystem/azure-private/2026-11/Agenda%20Item%203A%20-%20SWP%20-%20First-Read%20Draft%20Consultation%20Paper.pdf', 'First-read draft consultation paper.'),
  ('iesba-private-equity-and-other-external-invest-11d4', 'meeting', 'IESBA meeting (New York): Private Equity and Other External Investments', '2026-12-07', '2026-12-10', 'https://www.ethicsboard.org/_flysystem/azure-private/2026-11/Agenda%20Item%204B%20-%20Joint%20IESBA-IAASB%20PE%26OEI%20Action%20Plan.pdf', 'Joint IESBA-IAASB Action Plan.'),
  ('iesba-adoption-and-implementation-a-i-working--019c', 'meeting', 'IESBA meeting (New York): Adoption and Implementation', '2026-12-07', '2026-12-10', 'https://www.ethicsboard.org/_flysystem/azure-private/2026-11/Agenda%20Item%205C%20-%20IESBA%20CAPA%20Partnership%20Joint%20Statement%20of%20Intent%20%28DRAFT%29.pdf', 'Includes the draft IESBA-CAPA Partnership Joint Statement of Intent.'),
  ('iesba-restructured-code-post-implementation-re-18e0', 'meeting', 'IESBA meeting (New York): Restructured Code PIR', '2026-12-07', '2026-12-10', 'https://www.ethicsboard.org/_flysystem/azure-private/2026-11/Agenda%20Item%206A%20-%20Restructured%20Code%20PIR%20-%20Project%20Team%20Final%20Report.pdf', 'Project team final report; proposed action plan.'),
  ('iesba-role-of-chief-financial-officers-cfos-c002', 'meeting', 'IESBA meeting (New York): Role of CFOs (Phase 2)', '2026-12-07', '2026-12-10', 'https://www.ethicsboard.org/_flysystem/azure-private/2026-11/Agenda%20Item%207%20-%20Role%20of%20CFOs%20Phase%202%20%28Cover%20Note%29.pdf', 'Cover note.'),
  ('iesba-trends-and-risk-committee-formerly-eioc-91f1', 'meeting', 'IESBA meeting (New York): Trends and Risk Committee', '2026-12-07', '2026-12-10', 'https://www.ethicsboard.org/_flysystem/azure-private/2026-11/Agenda%20Item%2011B%20-%20December%202026%20TRO%20Report%20-%20Presentation.pdf', 'First Trends and Risk report.'),
  ('iesba-noclar-post-implementation-review-e1d9', 'meeting', 'IESBA meeting (New York): NOCLAR PIR analysis', '2026-12-07', '2026-12-10', 'https://www.ethicsboard.org/meetings/december-7-10-2026-nyc', 'Analysis of survey responses expected.'),
  ('iesba-technology-working-group-d509', 'meeting', 'IESBA meeting (New York): technology non-authoritative material', '2026-12-07', '2026-12-10', 'https://www.ethicsboard.org/meetings/december-7-10-2026-nyc', 'Agreement on the AI guidance is targeted for this meeting.')
) as v(project_id, type, title, start_date, end_date, url, notes)
where exists (select 1 from public.std_projects p where p.id = v.project_id)
on conflict (project_id, type, start_date, (coalesce(end_date, start_date))) do update
   set url = coalesce(std_events.url, excluded.url);

-- check: IESBA projects and dates now in the tracker
select (select count(*) from public.std_projects where pao_id = 'iesba') as iesba_projects,
       (select count(*) from public.std_events e join public.std_projects p on p.id = e.project_id where p.pao_id = 'iesba') as iesba_dates;
