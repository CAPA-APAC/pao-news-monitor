-- PAO News Monitor - update 25: Events tab (the big conferences and congresses)
-- Paste this whole file into Supabase > SQL Editor > New query, then press Run. Safe to run more than once.
--
-- The Events tab lists the major conferences, congresses and summits run by the PAOs in the member list (and the
-- bodies CAPA works with): MIA's international conference, the World Congress of Accountants and so on. Workshops,
-- webinars and CPD seminars are left out on purpose.
--   pao_events  one row per event, filed under a PAO. Dates can be marked 'provisional' until the organiser confirms them.
-- Rows are added by hand on the Events tab (people who may "Add items") or loaded from supabase/seed-events.sql.
-- Everyone with access can read; only people with "Add items" can change.

create table if not exists public.pao_events (
  id          bigserial primary key,
  pao_id      text not null references public.paos(id) on delete cascade,
  title       text not null,
  start_date  date not null,
  end_date    date,                   -- empty = a one-day event
  city        text,
  country     text,
  url         text,
  notes       text,
  status      text not null default 'confirmed' check (status in ('confirmed', 'provisional', 'cancelled')),
  source      text not null default 'manual' check (source in ('manual', 'seed')),
  created_by  text,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now(),
  constraint pao_events_dates check (end_date is null or end_date >= start_date)
);
create index if not exists pao_events_start_idx on public.pao_events (start_date);
create index if not exists pao_events_pao_idx on public.pao_events (pao_id);
-- the same event (same organisation, name and start day) is stored once, so the seed file can be re-run safely
create unique index if not exists pao_events_once on public.pao_events (pao_id, title, start_date);

alter table public.pao_events enable row level security;
revoke all on public.pao_events from anon;
grant select, insert, update, delete on public.pao_events to authenticated;
grant usage, select on sequence public.pao_events_id_seq to authenticated;

drop policy if exists "team reads events" on public.pao_events;
drop policy if exists "team edits events" on public.pao_events;
create policy "team reads events" on public.pao_events for select to authenticated using (public.has_access());
create policy "team edits events" on public.pao_events for all to authenticated
  using (public.has_perm('add_items')) with check (public.has_perm('add_items'));
