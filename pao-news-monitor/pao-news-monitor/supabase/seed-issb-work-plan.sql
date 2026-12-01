-- ISSB work plan: the sustainability projects on https://www.ifrs.org/projects/work-plan/#ifrs-sustainability-projects
-- Paste this whole file into Supabase > SQL Editor > New query and press Run. Run supabase/update-23.sql and
-- seed-stakeholder-projects.sql first. Safe to run more than once.
--
-- The work plan page loads its table with a script, so this list comes from the ISSB's own updates (Oct and Nov 2026),
-- the project pages and the ISSB and SASB project papers. 8 projects: 4 from the first import get the new stage, dates and a
-- link (unless you edited them by hand), and 4 are new. Only dates that are a real day are on the calendar (the nature-related
-- consultation, the SASB comment deadlines, the IFRS S2 amendments effective date); everything else stays in the description.

insert into public.std_projects (id, pao_id, title, description, url, status, source, created_by)
select v.id, 'issb', v.title, v.description, v.url, 'active', 'manual', 'import: ISSB work plan'
from (values
  ('issb-nature-related-disclosures-renamed-from--3eac', 'Nature-related disclosures', 'Stage: Exposure Draft - open for comment (a proposed IFRS Sustainability Disclosure Practice Statement, launched 22 Oct 2026) · Next milestone: Comments due 19 Feb 2027, then the ISSB decides whether to issue a Practice Statement or another form, such as a Standard', 'https://www.ifrs.org/projects/work-plan/biodiversity-ecosystems-and-ecosystem-services/'),
  ('issb-enhancing-sasb-standards-phase-1-nine-st-a63a', 'Enhancing SASB Standards - phase 1 (nine standards)', 'Stage: Exposure Draft - ISSB redeliberating the feedback (July 2025 ED: comprehensive amendments to nine standards and targeted amendments to 41) · Next milestone: Final amendments, no date given · Comments closed 30 Nov 2025', 'https://www.ifrs.org/projects/work-plan/enhancing-the-sasb-standards/'),
  ('issb-enhancing-sasb-standards-remaining-three-8665', 'Enhancing SASB Standards - remaining three standards', 'Stage: Exposure Draft (Mar 2026) - feedback discussed at the 18 Nov 2026 ISSB meeting · Next milestone: Amendments, no date given · Comments closed 24 Jul 2026', 'https://www.ifrs.org/projects/work-plan/enhancing-sasb-standards-phase-1-cont/'),
  ('issb-enhancing-sasb-standards-next-phase-tech-cdcc', 'Enhancing SASB Standards - next phase (Technology and Communications, six standards)', 'Stage: Planning - in Jul 2026 the ISSB decided to enhance the six SASB Standards in the Technology and Communications sector · Next milestone: Early review of the industry classifications; no date given', 'https://www.ifrs.org/content/dam/ifrs/meetings/2026/july/issb/ap6-priorities-for-next-phase-sasb-enhancements.pdf'),
  ('issb-workforce-related-disclosures-formerly-h-6787', 'Workforce-related disclosures (formerly human capital)', 'Stage: Research - renamed Workforce-related Disclosures at the 24 Sep 2026 ISSB meeting; scope unchanged (a company''s own workforce and its value-chain workers) · Next milestone: Decision on whether to move to standard-setting, possibly a Practice Statement like nature; no date given', 'https://www.ifrs.org/projects/work-plan/human-capital/'),
  ('issb-ifrs-s2-ghg-emissions-amendments-cca9', 'IFRS S2 GHG emissions amendments', 'Stage: Issued Dec 2025 · Effective: Periods beginning on or after 1 Jan 2027, early application permitted · Notes: the ISSB is also assessing whether IFRS S2 should reference the newer GHG Protocol standards', 'https://www.ifrs.org/projects/completed-projects/2025/amendments-to-disclosure-of-greenhouse-gas-emissions-s2/'),
  ('issb-supporting-implementation-of-ifrs-s1-and-e191', 'Supporting implementation of IFRS S1 and IFRS S2 (Transition Implementation Group)', 'Stage: Ongoing · Notes: the Transition Implementation Group meets to discuss implementation questions (July and Nov 2026 meetings); educational materials and training continue', 'https://www.ifrs.org/groups/tig-ifrs-s1-and-ifrs-s2/'),
  ('issb-issb-agenda-consultation-4d1b', 'ISSB agenda consultation', 'Stage: Runs alongside the IASB agenda consultation · Next milestone: Work starts late 2026; stakeholder consultation in 2027', 'https://www.ifrs.org/projects/work-plan/fourth-agenda-consultation')
) as v(id, title, description, url)
where exists (select 1 from public.paos p where p.id = 'issb')
on conflict (id) do update
   set title       = case when std_projects.created_by like 'import:%' then excluded.title else std_projects.title end,
       description = case when std_projects.created_by like 'import:%' then excluded.description else std_projects.description end,
       url         = coalesce(std_projects.url, excluded.url),
       updated_at  = now();

insert into public.std_events (project_id, type, title, start_date, end_date, url, notes, source, created_by)
select v.project_id, v.type, v.title, v.start_date::date, v.end_date::date, v.url, v.notes, 'manual', 'import: ISSB work plan'
from (values
  ('issb-nature-related-disclosures-renamed-from--3eac', 'exposure_draft', 'Exposure draft: comment period', '2026-10-22', '2027-02-19', 'https://www.ifrs.org/projects/work-plan/biodiversity-ecosystems-and-ecosystem-services/ed-cl-nature-related-disclosures/', 'Launched at COP17; 120-day comment period.'),
  ('issb-enhancing-sasb-standards-phase-1-nine-st-a63a', 'exposure_draft', 'Comments closed', '2025-11-30', null, 'https://www.ifrs.org/projects/work-plan/enhancing-the-sasb-standards/ed-cl-sasb/', null),
  ('issb-enhancing-sasb-standards-remaining-three-8665', 'exposure_draft', 'Comments closed', '2026-07-24', null, 'https://www.ifrs.org/projects/work-plan/enhancing-sasb-standards-phase-1-cont/ed-cl-sasb-cont/', null),
  ('issb-ifrs-s2-ghg-emissions-amendments-cca9', 'implementation', 'Effective for periods beginning on or after', '2027-01-01', null, 'https://www.ifrs.org/projects/completed-projects/2025/amendments-to-disclosure-of-greenhouse-gas-emissions-s2/', null)
) as v(project_id, type, title, start_date, end_date, url, notes)
where exists (select 1 from public.std_projects p where p.id = v.project_id)
on conflict (project_id, type, start_date, (coalesce(end_date, start_date))) do update
   set url = coalesce(std_events.url, excluded.url);

-- check: ISSB projects and dates now in the tracker
select (select count(*) from public.std_projects where pao_id = 'issb') as issb_projects,
       (select count(*) from public.std_events e join public.std_projects p on p.id = e.project_id where p.pao_id = 'issb') as issb_dates;
