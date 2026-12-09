-- PAO News Monitor - the conferences the weekly Events search looks for (see update-26.sql).
-- Paste into Supabase > SQL Editor > New query, then press Run. Safe to run more than once: a series that is already
-- there is left alone, and a series whose organisation is not in your member list is skipped.
-- To stop searching one, set active = false in the pao_event_series table (Table Editor); to add one, add a row.
-- name = the event without its year; match_key = lower-case words found in the titles of its events; url = the
-- organiser's own event page (may be empty); query = the news search.

insert into public.pao_event_series (id, pao_id, name, match_key, url, query)
select v.id, v.pao_id, v.name, v.match_key, v.url, v.query
from (values
  ('wcoa',      'ifac',          'World Congress of Accountants',                         'world congress of accountants',   'https://www.ifac.org/wcoa',                                         'World Congress of Accountants WCOA'),
  ('wofa',      'icai',          'World Forum of Accountants (WOFA)',                     'wofa',                            'https://wofa.icai.org/',                                            'WOFA World Forum of Accountants ICAI'),
  ('gcmac',     'icmai',         'Global Cost and Management Accountants Convention (GCMAC)', 'gcmac',                      null,                                                                'ICMAI Global Cost and Management Accountants Convention GCMAC'),
  ('ncmac',     'icmai',         'National Cost and Management Accountants'' Convention (NCMAC)', 'ncmac',                  null,                                                                'ICMAI National Cost and Management Accountants Convention NCMAC'),
  ('adb-am',    'adb',           'ADB Annual Meeting',                                    'adb annual meeting',              null,                                                                'ADB Annual Meeting of the Board of Governors'),
  ('mia-conf',  'mia',           'MIA International Accountants Conference',              'international accountants conference', 'https://miaconference.mia.org.my/',                        'MIA International Accountants Conference Kuala Lumpur'),
  ('engage',    'aicpa',         'AICPA & CIMA ENGAGE',                                   'engage',                          'https://aicpaengage.com/',                                          'AICPA CIMA ENGAGE conference'),
  ('ifrs-conf', 'iasb',          'IFRS Foundation Conference',                            'ifrs foundation conference',      'https://informaconnect.com/ifrs-foundation/',                       'IFRS Foundation Conference London'),
  ('asosai',    'asosai',        'ASOSAI Assembly',                                       'asosai',                          null,                                                                'ASOSAI Assembly Asian Organization of Supreme Audit Institutions'),
  ('incosai',   'intosai',       'INCOSAI (INTOSAI Congress)',                            'incosai',                         null,                                                                'INCOSAI INTOSAI Congress'),
  ('wbg-spring','wbg',           'IMF-World Bank Spring Meetings',                        'spring meetings',                 'https://www.worldbank.org/en/meetings/splash/about',                'IMF World Bank Spring Meetings'),
  ('wbg-annual','wbg',           'IMF-World Bank Annual Meetings',                        'annual meetings',                 'https://www.worldbank.org/en/meetings/splash/about',                'IMF World Bank Annual Meetings'),
  ('cpa-cong',  'cpa-australia', 'CPA Congress',                                          'cpa congress',                    'https://www.cpaaustralia.com.au/training-and-events/cpa-congress',  'CPA Australia CPA Congress'),
  ('icaew-ac',  'icaew',         'ICAEW Annual Conference',                               'icaew annual conference',         'https://www.icaew.com/learning-and-development/events/icaew-annual-conference', 'ICAEW Annual Conference'),
  ('isca-conf', 'isca',          'ISCA Conference',                                       'isca conference',                 'https://iscaconference.isca.org.sg/',                               'ISCA Conference Singapore accountants'),
  ('casl-nat',  'ca-sri-lanka',  'National Conference of Chartered Accountants',          'national conference of chartered accountants', null,                                                'CA Sri Lanka National Conference of Chartered Accountants'),
  ('cmasl-nmac','cmasl',         'National Management Accounting Conference',             'national management accounting conference', null,                                                  'CMA Sri Lanka National Management Accounting Conference'),
  ('picpa',     'picpa',         'PICPA Annual National Convention',                      'picpa annual national convention', null,                                                           'PICPA Annual National Convention'),
  ('safa',      'safa',          'SAFA International Conference',                         'safa international conference',   null,                                                                'SAFA South Asian Federation of Accountants International Conference'),
  ('iaa-cumbre','iaa',           'Cumbre de las Americas',                                'cumbre de las americas',          null,                                                                'Cumbre de las Americas Asociacion Interamericana de Contabilidad'),
  ('csoec',     'csoec',         'Congres de l''Ordre des experts-comptables',            'congres de l''ordre des experts-comptables', null,                                                 'Congres de l''Ordre des experts-comptables'),
  ('pasai',     'pasai',         'PASAI Congress',                                        'pasai',                           null,                                                                'PASAI Congress Pacific Association of Supreme Audit Institutions'),
  ('pafa-acoa', 'pafa',          'Africa Congress of Accountants (ACOA)',                 'africa congress of accountants',  null,                                                                'PAFA Africa Congress of Accountants ACOA'),
  ('afa-conf',  'afa',           'AFA Conference',                                        'afa conference',                  null,                                                                'ASEAN Federation of Accountants AFA Conference')
) as v(id, pao_id, name, match_key, url, query)
join public.paos p on p.id = v.pao_id
on conflict (id) do nothing;
