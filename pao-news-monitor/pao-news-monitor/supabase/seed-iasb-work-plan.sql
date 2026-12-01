-- IASB work plan: the accounting projects on https://www.ifrs.org/projects/work-plan/#ifrs-accounting-projects
-- Paste this whole file into Supabase > SQL Editor > New query and press Run. Run supabase/update-23.sql and
-- seed-stakeholder-projects.sql first. Safe to run more than once.
--
-- The work plan page loads its table with a script, so this list comes from the IASB's own work plan update (Oct 2026)
-- and project update (Nov 2026 meeting of the Global Preparers Forum), plus the project pages. 17 projects: 9 from the first import
-- get the new stage, expected dates and a link (unless you edited them by hand), and 8 are new (reviews, maintenance and
-- pipeline items, the agenda consultation). Only dates that are a real day are on the calendar; "H1 2027", "Q4 2026" and so on stay in the description.
-- Not touched: IFRS 18 amendments, IFRS for SMEs consolidation exception, IFRS 20, Cryptoassets and IFRS 16 targeted improvements
-- (from the first import). The ISSB's projects are not in this file.

insert into public.std_projects (id, pao_id, title, description, url, status, source, created_by)
select v.id, 'iasb', v.title, v.description, v.url, 'active', 'manual', 'import: IASB work plan'
from (values
  ('iasb-risk-mitigation-accounting-ifrs-9-ifrs-7-0d7e', 'Risk Mitigation Accounting (IFRS 9 / IFRS 7)', 'Stage: Exposure Draft - comments open · Next milestone: Comments due 30 Nov 2026 (240-day period) · Feedback expected Q1 2027 · Notes: the ED proposes withdrawing IAS 39 and invites fieldwork on net repricing risk management', 'https://www.ifrs.org/projects/work-plan/dynamic-risk-management/'),
  ('iasb-presentation-of-taxes-or-other-charges-t-30dd', 'Presentation of Taxes or Other Charges that Are Not Tax Expense or Income', 'Stage: Maintenance - Exposure Draft being prepared · Next milestone: Exposure Draft expected Q4 2026 · Notes: the IASB tentatively decided certain government charges that directly substitute for income tax would go in the income taxes category', 'https://www.ifrs.org/projects/work-plan/presentation-taxes-other-changes-not-income-taxes-scope-ias-12-ifrs-18/'),
  ('iasb-business-combinations-disclosures-goodwi-81b3', 'Business Combinations - Disclosures; Goodwill and Impairment', 'Stage: Exposure Draft - redeliberation · Next milestone: Decision on project direction, H1 2027 (the Oct 2026 work plan update said Q1 2027)', 'https://www.ifrs.org/projects/work-plan/goodwill-and-impairment/'),
  ('iasb-equity-method-0ebe', 'Equity Method', 'Stage: Technical discussions concluded · Next milestone: Revised IAS 28 expected H1 2027 · Effective: Periods beginning on or after 1 Jan 2029, early application permitted (when issued)', 'https://www.ifrs.org/projects/work-plan/equity-method/'),
  ('iasb-financial-instruments-with-characteristi-2a87', 'Financial Instruments with Characteristics of Equity', 'Stage: Exposure Draft - redeliberation · Next milestone: Final amendments expected 2027', 'https://www.ifrs.org/projects/work-plan/financial-instruments-with-characteristics-of-equity'),
  ('iasb-amortised-cost-measurement-ifrs-9-4e05', 'Amortised Cost Measurement (IFRS 9)', 'Stage: Standard-setting - Exposure Draft being prepared · Next milestone: Exposure Draft expected 2027', 'https://www.ifrs.org/projects/work-plan/amortised-cost-measurement'),
  ('iasb-statement-of-cash-flows-and-related-matt-6b3a', 'Statement of Cash Flows and Related Matters', 'Stage: Standard-setting - Exposure Draft being prepared · Next milestone: Exposure Draft expected 2027', 'https://www.ifrs.org/projects/work-plan/statement-of-cash-flows-and-related-matters'),
  ('iasb-intangible-assets-afa7', 'Intangible Assets', 'Stage: Research - exploring initial streams · Next milestone: Decision on project direction, due Nov 2026 (check the outcome)', 'https://www.ifrs.org/projects/work-plan/intangible-assets'),
  ('iasb-ifrs-9-hedge-accounting-post-implementat-f6b6', 'IFRS 9 hedge accounting post-implementation review', 'Stage: Request for Information · Next milestone: Comments close 26 Jan 2027 · Feedback expected H1 2027', 'https://www.ifrs.org/projects/work-plan/post-implementation-review-of-ifrs-9-hedge-accounting/'),
  ('iasb-provisions-targeted-improvements-ias-37-c67b', 'Provisions - targeted improvements (IAS 37)', 'Stage: Redeliberating the Exposure Draft · Next milestone: Final amendments expected H1 2027', 'https://www.ifrs.org/projects/work-plan/provisions/'),
  ('iasb-post-implementation-review-of-ifrs-16-le-6fa1', 'Post-implementation review of IFRS 16 Leases', 'Stage: Review concluded - IFRS 16 is working as intended; the IASB will explore lower costs for lease liability remeasurement and discount rates, rent concession accounting and the total cash outflow disclosure · Next milestone: Project Summary and Feedback Statement, Nov 2026 (an earlier update said Q4 2026)', 'https://www.ifrs.org/projects/post-implementation-reviews'),
  ('iasb-post-implementation-review-of-ifrs-17-in-bf91', 'Post-implementation review of IFRS 17 Insurance Contracts', 'Stage: Pipeline - not yet active · Next milestone: Staff paper expected before the end of 2026', 'https://www.ifrs.org/projects/post-implementation-reviews'),
  ('iasb-fair-value-option-for-investments-in-ass-ab86', 'Fair value option for investments in associates and joint ventures (IAS 28 amendments)', 'Stage: Issued Jun 2026 · Effective: When a company first applies IFRS 18 (1 Jan 2027)', 'https://www.ifrs.org/projects/work-plan/'),
  ('iasb-international-tax-reform-pillar-two-mode-8e13', 'International Tax Reform - Pillar Two model rules (targeted improvements)', 'Stage: Maintenance - not yet active · Next milestone: Expected H1 2027 · Notes: amendments to IAS 12 and the IFRS for SMEs', 'https://www.ifrs.org/projects/work-plan/'),
  ('iasb-ifrs-6-exemption-removing-its-temporary--0f53', 'IFRS 6 exemption - removing its temporary nature', 'Stage: Annual improvements - not yet active · Next milestone: Timing to be decided · Notes: the IASB will decide whether to remove the temporary nature of the IFRS 6 exemption or make it permanent', 'https://www.ifrs.org/projects/work-plan/'),
  ('iasb-credit-risk-disclosures-targeted-improve-6814', 'Credit risk disclosures (targeted improvements)', 'Stage: Maintenance - start timing under monitoring · Next milestone: No date given', 'https://www.ifrs.org/projects/work-plan/'),
  ('iasb-fourth-agenda-consultation-784b', 'Fourth agenda consultation', 'Stage: Starting late 2026 · Next milestone: Stakeholder consultation in 2027 · Notes: candidate topics include operating segments, pollutant pricing mechanisms, hyperinflationary accounting and cryptoassets', 'https://www.ifrs.org/projects/work-plan/fourth-agenda-consultation')
) as v(id, title, description, url)
where exists (select 1 from public.paos p where p.id = 'iasb')
on conflict (id) do update
   set title       = case when std_projects.created_by like 'import:%' then excluded.title else std_projects.title end,
       description = case when std_projects.created_by like 'import:%' then excluded.description else std_projects.description end,
       url         = coalesce(std_projects.url, excluded.url),
       updated_at  = now();

insert into public.std_events (project_id, type, title, start_date, end_date, url, notes, source, created_by)
select v.project_id, v.type, v.title, v.start_date::date, v.end_date::date, v.url, v.notes, 'manual', 'import: IASB work plan'
from (values
  ('iasb-risk-mitigation-accounting-ifrs-9-ifrs-7-0d7e', 'exposure_draft', 'Comments due (extended)', '2026-11-30', null, 'https://www.ifrs.org/projects/work-plan/dynamic-risk-management/ed-cl-risk-mitigation-accounting/', 'Comment deadline was extended to this date.'),
  ('iasb-ifrs-9-hedge-accounting-post-implementat-f6b6', 'call_for_comments', 'Request for Information: comments close', '2027-01-26', null, 'https://www.ifrs.org/content/dam/ifrs/project/pir-ifrs-9-hedge-accounting/rfi-iasb-2026-1-pir-9-7-hedge-accounting.pdf', null),
  ('iasb-equity-method-0ebe', 'implementation', 'Revised IAS 28 effective (expected)', '2029-01-01', null, 'https://www.ifrs.org/projects/work-plan/equity-method/', 'For periods beginning on or after this date; early application permitted. The revised standard is expected to be issued in H1 2027.'),
  ('iasb-fair-value-option-for-investments-in-ass-ab86', 'implementation', 'Effective with first application of IFRS 18', '2027-01-01', null, 'https://www.ifrs.org/projects/work-plan/', 'Takes effect when the company first applies IFRS 18.')
) as v(project_id, type, title, start_date, end_date, url, notes)
where exists (select 1 from public.std_projects p where p.id = v.project_id)
on conflict (project_id, type, start_date, (coalesce(end_date, start_date))) do update
   set url = coalesce(std_events.url, excluded.url);

-- check: IASB projects and dates now in the tracker
select (select count(*) from public.std_projects where pao_id = 'iasb') as iasb_projects,
       (select count(*) from public.std_events e join public.std_projects p on p.id = e.project_id where p.pao_id = 'iasb') as iasb_dates;
