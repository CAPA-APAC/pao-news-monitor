-- IAASB work plan: the projects and dates on https://www.iaasb.org/consultations-projects/work-plan
-- (Summary Work Plan for 2024-2027, updated September 2026). Paste this whole file into Supabase > SQL Editor > New query
-- and press Run. Run supabase/update-23.sql and seed-stakeholder-projects.sql first. Safe to run more than once.
--
-- 14 projects and initiatives, each with a link to its IAASB page and its stage, next milestone and later dates in the
-- description. Only dates the IAASB gives as a real day are on the calendar (comment deadlines, the survey period,
-- the ISSA 5000 effective date, the 7-10 Dec 2026 board meeting with a link to each issues paper). Month-only dates
-- ("Jun 2027", "Q4 2026") stay in the description, as in the first import.
-- Rows from the first import (6 of these) get the new stage text and link, unless you have edited them by hand.
-- "Technology and other subject-matter assurance areas" is renamed "Other Assurance Engagements", the work plan's name for it.

insert into public.std_projects (id, pao_id, title, description, url, status, source, created_by)
select v.id, 'iaasb', v.title, v.description, v.url, 'active', 'manual', 'import: IAASB work plan'
from (values
  ('iaasb-audit-evidence-and-risk-response-isa-330-7487', 'Audit Evidence and Risk Response (ISA 330 / 500 / 520)', 'Stage: Exposure Draft - out for comment · Next milestone: Comments due 15 Dec 2026 · Final approval: Dec 2027 (per the IAASB work plan page)', 'https://www.iaasb.org/consultations-projects/audit-evidence-and-risk-response-isa-330-isa-500-isa-520'),
  ('iaasb-isa-for-less-complex-entities-first-revi-eb1f', 'ISA for Less Complex Entities (first revision)', 'Stage: Exposure Draft - out for comment (22 Jul to 17 Nov 2026) · Next milestone: Final approval Jun 2027', 'https://www.iaasb.org/consultations-projects/first-revision-isa-less-complex-entities'),
  ('iaasb-isa-500-series-revising-isa-501-and-505-1296', 'ISA 500 Series (revising ISA 501 and 505)', 'Stage: Exposure Draft development (first full drafts discussed Sep 2026) · Next milestone: Exposure drafts reviewed at the Dec 2026 board meeting; consultation expected to open Feb 2027, subject to approval · Final approval: Mar 2028', 'https://www.iaasb.org/consultations-projects/isa-500-series'),
  ('iaasb-isre-2410-revised-interim-financial-info-7919', 'ISRE 2410 (Revised) - interim financial information review', 'Stage: Consideration of comments (comments closed 3 Sep 2026) · Next milestone: Board discussion Dec 2026 · Final approval: Jun 2027', 'https://www.iaasb.org/consultations-projects/review-interim-financial-information-isre-2410'),
  ('iaasb-post-implementation-review-of-isa-315-re-e68d', 'Post-implementation review of ISA 315 (Revised 2019)', 'Stage: Implementation - information gathering (Jun to Dec 2026) · Next milestone: Project plan Jan 2027; public survey Apr 2027; comments close Aug 2027 · Recommendations: Mar 2028', 'https://www.iaasb.org/consultations-projects/post-implementation-review-isa-315-revised-2019'),
  ('iaasb-post-implementation-review-of-isa-540-re-77fc', 'Post-implementation review of ISA 540 (Revised)', 'Stage: Implementation - analysing survey feedback; more outreach in Q4 2026 · Next milestone: Recommendations and draft Feedback Statement, Dec 2026 · Notes: public survey ran 17 Feb to 15 Jun 2026', 'https://www.iaasb.org/consultations-projects/post-implementation-review-isa-540-revised'),
  ('iaasb-technology-quality-management-workstream-0f6c', 'Technology Quality Management workstream', 'Stage: Implementation - developing a series of four guides · Next milestone: Second guide Dec 2026 (first guide was due at the Oct 2026 mid-quarter meeting) · Series approval targeted Jun 2027', 'https://www.iaasb.org/consultations-projects/technology-quality-management-workstream'),
  ('iaasb-technology-and-other-subject-matter-assu-29c4', 'Other Assurance Engagements (subject-matter assurance other than sustainability)', 'Stage: Information gathering (began Q2 2026) · Next milestone: Final recommendations report at the Dec 2026 board meeting', 'https://www.iaasb.org/iaasb-consultations/latest-our-projects'),
  ('iaasb-private-equity-and-other-external-invest-8d3b', 'Private Equity and Other External Investments (joint with IESBA)', 'Stage: Phase 1 information gathering - joint initiative with the IESBA (IAASB joined Jul 2026) · Next milestone: Update at the Dec 2026 board meeting', 'https://www.iaasb.org/iaasb-consultations/latest-our-projects'),
  ('iaasb-2028-2031-strategy-and-work-plan-914b', '2028-2031 Strategy and Work Plan', 'Stage: Developing a consultation paper on the proposed strategy and work plan · Next milestone: Consultation paper discussed at the Dec 2026 board meeting', 'https://www.iaasb.org/iaasb-consultations/latest-our-projects'),
  ('iaasb-issa-5000-adoption-and-implementation-481d', 'ISSA 5000 adoption and implementation', 'Stage: Ongoing - implementation support · Effective: 15 Dec 2026 (early adoption encouraged) · Notes: more FAQs planned for Q4 2026, including joint IAASB-IESBA group engagement FAQs', 'https://www.iaasb.org/consultations-projects/issa-5000-adoption-and-implementation'),
  ('iaasb-technology-position-initiative-5657', 'Technology Position initiative', 'Stage: Ongoing - carrying out the Technology Position · Notes: Catalog of Issues and Possible Actions is updated at least twice a year; version 3 published Jul 2026', 'https://www.iaasb.org/consultations-projects/technology-position-initiative'),
  ('iaasb-iaasb-iasb-liaison-b96c', 'IAASB-IASB Liaison', 'Stage: Ongoing · Notes: working group that follows IASB developments and the auditability of IASB proposals; board papers Dec 2026', 'https://www.iaasb.org/consultations-projects/iaasb-iasb-liaison'),
  ('iaasb-professional-skepticism-consultation-gro-2a3f', 'Professional Skepticism Consultation Group', 'Stage: Ongoing · Notes: the page lists activity from 2015 to 2019 only', 'https://www.iaasb.org/consultations-projects/professional-skepticism-consultation-group')
) as v(id, title, description, url)
where exists (select 1 from public.paos p where p.id = 'iaasb')
on conflict (id) do update
   set title       = case when std_projects.created_by like 'import:%' then excluded.title else std_projects.title end,
       description = case when std_projects.created_by like 'import:%' then excluded.description else std_projects.description end,
       url         = coalesce(std_projects.url, excluded.url),
       updated_at  = now();

insert into public.std_events (project_id, type, title, start_date, end_date, url, notes, source, created_by)
select v.project_id, v.type, v.title, v.start_date::date, v.end_date::date, v.url, v.notes, 'manual', 'import: IAASB work plan'
from (values
  ('iaasb-audit-evidence-and-risk-response-isa-330-7487', 'exposure_draft', 'Comments due', '2026-12-15', null, 'https://www.iaasb.org/focus-areas/strengthening-risk-based-audit-framework-proposed-revisions-isa-330-isa-500-and-isa-520', 'Exposure drafts for ISA 330, ISA 500 and ISA 520 were approved in Jun 2026 and issued in Aug 2026.'),
  ('iaasb-isa-for-less-complex-entities-first-revi-eb1f', 'exposure_draft', 'Exposure draft', '2026-07-22', '2026-11-17', 'https://www.iaasb.org/consultations-projects/first-revision-isa-less-complex-entities', null),
  ('iaasb-isre-2410-revised-interim-financial-info-7919', 'exposure_draft', 'Comments closed', '2026-09-03', null, 'https://www.iaasb.org/publications/proposed-international-standard-review-engagements-2410-revised', null),
  ('iaasb-post-implementation-review-of-isa-540-re-77fc', 'call_for_comments', 'Public survey', '2026-02-17', '2026-06-15', 'https://www.iaasb.org/publications/post-implementation-review-isa-540-revised-survey', null),
  ('iaasb-issa-5000-adoption-and-implementation-481d', 'implementation', 'ISSA 5000 effective', '2026-12-15', null, 'https://www.iaasb.org/focus-areas/understanding-international-standard-sustainability-assurance-5000', 'For sustainability assurance engagements; early adoption is encouraged.'),
  ('iaasb-isa-500-series-revising-isa-501-and-505-1296', 'meeting', 'IAASB board meeting: ISA 500 Series exposure drafts', '2026-12-07', '2026-12-10', 'https://www.iaasb.org/_flysystem/azure-private/2026-11/20261207-Agenda-Item-2%20-500-Series-Issues-Paper.pdf', 'Madrid. Issues paper linked.'),
  ('iaasb-technology-quality-management-workstream-0f6c', 'meeting', 'IAASB board meeting: Technology QM guides', '2026-12-07', '2026-12-10', 'https://www.iaasb.org/_flysystem/azure-private/2026-11/20261207-Agenda-Item-3%20-TechQM-Issues-Paper_0.pdf', 'Madrid. Issues paper linked.'),
  ('iaasb-2028-2031-strategy-and-work-plan-914b', 'meeting', 'IAASB board meeting: Strategy and Work Plan', '2026-12-07', '2026-12-10', 'https://www.iaasb.org/_flysystem/azure-private/2026-11/20261207-Agenda%20Item%2005%20-SWP-Issues%20Paper.pdf', 'Madrid. Issues paper linked.'),
  ('iaasb-post-implementation-review-of-isa-315-re-e68d', 'meeting', 'IAASB board meeting: PIR of ISA 315', '2026-12-07', '2026-12-10', 'https://www.iaasb.org/_flysystem/azure-private/2026-11/20261207-Agenda-Item-6-PIR315%28Revised%202019%29-Issues-Paper%28Final%29.pdf', 'Madrid. Issues paper linked.'),
  ('iaasb-private-equity-and-other-external-invest-8d3b', 'meeting', 'IAASB board meeting: Private Equity and Other External Investments', '2026-12-07', '2026-12-10', 'https://www.iaasb.org/_flysystem/azure-private/2026-11/20261207-Agenda-Item-7%20-Joint-IESBA-IAASB-PE%26OEI-Cover-Note-Final.pdf', 'Madrid. Cover note linked.'),
  ('iaasb-isre-2410-revised-interim-financial-info-7919', 'meeting', 'IAASB board meeting: ISRE 2410', '2026-12-07', '2026-12-10', 'https://www.iaasb.org/_flysystem/azure-private/2026-11/20261206-ISRE2410-Agenda%20Item%208-Issues.pdf', 'Madrid. Issues paper linked.'),
  ('iaasb-technology-and-other-subject-matter-assu-29c4', 'meeting', 'IAASB board meeting: Other Assurance Engagements final report', '2026-12-07', '2026-12-10', 'https://www.iaasb.org/_flysystem/azure-private/2026-11/20261207-Agenda-Item-9-Other_Assurance-Final_Report.pdf', 'Madrid. Final report linked.'),
  ('iaasb-technology-position-initiative-5657', 'meeting', 'IAASB board meeting: Technology Catalog', '2026-12-07', '2026-12-10', 'https://www.iaasb.org/_flysystem/azure-private/2026-11/20261207-Agenda-Item-10-Tech-Issues-Paper.pdf', 'Madrid. Issues paper linked.'),
  ('iaasb-post-implementation-review-of-isa-540-re-77fc', 'meeting', 'IAASB board meeting: PIR of ISA 540 (Revised)', '2026-12-07', '2026-12-10', 'https://www.iaasb.org/_flysystem/azure-private/2026-11/20261207-Agenda-Item-11%20-PIR-540R-Issues-Paper.pdf', 'Madrid. Issues paper linked.'),
  ('iaasb-iaasb-iasb-liaison-b96c', 'meeting', 'IAASB board meeting: Financial reporting (update from the IASB)', '2026-12-07', '2026-12-10', 'https://www.iaasb.org/_flysystem/azure-private/2026-11/20261207-Agenda-Item-4-Financial-Reporting-Cover-Note.pdf', 'Madrid. Cover note linked.')
) as v(project_id, type, title, start_date, end_date, url, notes)
where exists (select 1 from public.std_projects p where p.id = v.project_id)
on conflict (project_id, type, start_date, (coalesce(end_date, start_date))) do update
   set url = coalesce(std_events.url, excluded.url);

-- check: IAASB projects and dates now in the tracker
select (select count(*) from public.std_projects where pao_id = 'iaasb') as iaasb_projects,
       (select count(*) from public.std_events e join public.std_projects p on p.id = e.project_id where p.pao_id = 'iaasb') as iaasb_dates;
