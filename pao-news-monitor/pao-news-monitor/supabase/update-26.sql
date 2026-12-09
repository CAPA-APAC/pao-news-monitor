-- PAO News Monitor - update 26: Events tab - the weekly search
-- Paste this whole file into Supabase > SQL Editor > New query, then press Run. Safe to run more than once.
-- Needs update-25.sql first. Then run supabase/seed-event-series.sql once to load the list of conferences to search for.
--
-- Every Thursday the collector looks up the next dates of each conference listed in pao_event_series (the organiser's
-- own event page when there is one, plus a news search), and the AI reads what it found.
--   * A new edition it finds is added to pao_events with source = 'auto'. The Events tab shows it with a dotted
--     outline until a person clicks "Looks right" (which makes it a normal 'manual' row) or edits it.
--   * An event a person typed, or loaded from the seed file, is never changed by the search. If the search finds
--     different dates, they are saved as a suggestion (suggest_start / suggest_end) that the Events tab offers as
--     "Use these dates" or "Ignore". Ignored dates are remembered (suggest_ignored) and not offered again.
--   * Nothing is ever deleted by the search.

alter table public.pao_events drop constraint if exists pao_events_source_check;
alter table public.pao_events add constraint pao_events_source_check check (source in ('manual', 'seed', 'auto'));
alter table public.pao_events add column if not exists source_url      text;          -- the page the dates were read from
alter table public.pao_events add column if not exists checked_at      timestamptz;   -- last time the weekly search looked
alter table public.pao_events add column if not exists suggest_start   date;          -- different dates the search found
alter table public.pao_events add column if not exists suggest_end     date;
alter table public.pao_events add column if not exists suggest_url     text;
alter table public.pao_events add column if not exists suggest_ignored text;          -- 'start/end' a person said no to

create table if not exists public.pao_event_series (
  id              text primary key,
  pao_id          text not null references public.paos(id) on delete cascade,
  name            text not null,        -- the event's name without the year, e.g. 'MIA International Accountants Conference'
  match_key       text not null,        -- lower-case words that identify its events by title, e.g. 'international accountants conference'
  url             text,                 -- the organiser's own event page (optional)
  query           text not null,        -- the news search used to find the next edition
  active          boolean not null default true,
  last_checked_at timestamptz,
  last_result     text,
  created_at      timestamptz not null default now()
);

alter table public.pao_event_series enable row level security;
revoke all on public.pao_event_series from anon;
revoke insert, update, delete on public.pao_event_series from authenticated;   -- the collection (service key) maintains it
grant select on public.pao_event_series to authenticated;
drop policy if exists "team reads event series" on public.pao_event_series;
create policy "team reads event series" on public.pao_event_series for select to authenticated using (public.has_access());
