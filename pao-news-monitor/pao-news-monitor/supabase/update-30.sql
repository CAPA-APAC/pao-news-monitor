-- PAO News Monitor - update 30: ready for several people using the site at once
-- Paste this whole file into Supabase > SQL Editor > New query, then press Run. Safe to run more than once.
--
-- 1. Team and Viewer start with sensible permissions (Admin tab > Roles still changes them).
-- 2. Every item gets a version number. Saving a rating, note, category, type, title or move now says
--    "someone changed this a moment ago" instead of silently overwriting the other person.
-- 3. A history of every such change: what, old value, new value, who, when. Visible to everyone with access.
-- 4. Once a person has rated an item, a later AI run cannot replace the AI suggestion that was kept for the record.
-- 5. Ask AI conversations belong to the person who started them (admins can still read all).
-- 6. Two small helper tables for Ask AI (spreading questions across models; repeats of the same question).

-- ---------- 1. role defaults ----------
-- adds only; nothing a role already has is removed
insert into role_permissions (role, permission)
select r.name, p.permission
from (values ('team', 'remove_items'), ('team', 'ask_ai'), ('viewer', 'ask_ai')) as p(role, permission)
join roles r on r.name = p.role
on conflict do nothing;

-- ---------- 2. version number and last-changed time on items ----------
alter table items add column if not exists row_version int not null default 1;
alter table items add column if not exists updated_at  timestamptz not null default now();
create index if not exists items_updated_at on items (updated_at desc);

-- ---------- 3. history ----------
create table if not exists public.item_history (
  id          bigserial primary key,
  item_id     text not null,
  field       text not null,          -- relevance / category / notes / title / kind / pao_id / removed / ai_relevance
  old_value   text,
  new_value   text,
  changed_by  text not null,          -- an email, or the AI model's name, or 'system'
  changed_at  timestamptz not null default now()
);
create index if not exists item_history_item on public.item_history (item_id, changed_at desc);

alter table public.item_history enable row level security;
revoke all on public.item_history from anon, authenticated;
grant select on public.item_history to authenticated;       -- rows are written only by the trigger below
drop policy if exists "people with access read item history" on public.item_history;
create policy "people with access read item history" on public.item_history
  for select to authenticated using (public.has_access());

-- ---------- the trigger: bump the version, write the history, protect the AI record ----------
create or replace function public.items_track() returns trigger
language plpgsql security definer set search_path = public as $$
declare
  who   text := nullif(lower(coalesce(auth.jwt() ->> 'email', '')), '');
  human boolean := false;
  sys   text := coalesce(who, 'system');
begin
  -- once a person has rated an item, the AI's suggestion is kept exactly as it was
  if old.relevance is not null then
    new.ai_relevance        := old.ai_relevance;
    new.ai_relevance_reason := old.ai_relevance_reason;
    new.ai_relevance_model  := old.ai_relevance_model;
    new.ai_relevance_at     := old.ai_relevance_at;
  end if;

  if new.relevance is distinct from old.relevance then
    insert into item_history (item_id, field, old_value, new_value, changed_by) values (new.id, 'relevance', old.relevance, new.relevance, sys); human := true;
  end if;
  if new.category is distinct from old.category then
    insert into item_history (item_id, field, old_value, new_value, changed_by) values (new.id, 'category', old.category, new.category, sys); human := true;
  end if;
  if new.notes is distinct from old.notes then
    insert into item_history (item_id, field, old_value, new_value, changed_by) values (new.id, 'notes', old.notes, new.notes, sys); human := true;
  end if;
  if new.title is distinct from old.title then
    insert into item_history (item_id, field, old_value, new_value, changed_by) values (new.id, 'title', old.title, new.title, sys); human := true;
  end if;
  if new.kind is distinct from old.kind then
    insert into item_history (item_id, field, old_value, new_value, changed_by) values (new.id, 'kind', old.kind, new.kind, sys); human := true;
  end if;
  if new.pao_id is distinct from old.pao_id then
    insert into item_history (item_id, field, old_value, new_value, changed_by) values (new.id, 'pao_id', old.pao_id, new.pao_id, sys); human := true;
  end if;
  if (new.removed_at is null) is distinct from (old.removed_at is null) then
    insert into item_history (item_id, field, old_value, new_value, changed_by)
    values (new.id, 'removed', case when old.removed_at is null then 'no' else 'yes' end, case when new.removed_at is null then 'no' else 'yes' end, sys); human := true;
  end if;
  if new.ai_relevance is distinct from old.ai_relevance then
    insert into item_history (item_id, field, old_value, new_value, changed_by)
    values (new.id, 'ai_relevance', old.ai_relevance, new.ai_relevance, coalesce(new.ai_relevance_model, 'AI'));
  end if;

  if human then
    new.row_version := old.row_version + 1;
    new.updated_at  := now();
    -- the name on "Rated by" comes from the login, not from what the page sent
    if who is not null then new.reviewed_by := who; end if;
  end if;
  return new;
end $$;

drop trigger if exists items_track on items;
create trigger items_track before update on items
  for each row execute function public.items_track();

revoke all on function public.items_track() from public, anon, authenticated;

-- ---------- 5. Ask AI conversations are private to their owner (admins see all) ----------
drop policy if exists "people with ask_ai permission read threads" on ask_ai_threads;
drop policy if exists "owner or admin reads threads" on ask_ai_threads;
create policy "owner or admin reads threads" on ask_ai_threads
  for select to authenticated
  using (public.has_perm('ask_ai') and (public.is_admin() or lower(started_by) = lower(auth.jwt() ->> 'email')));

-- ---------- 6. Ask AI helpers (only the Ask AI function touches these) ----------
-- one row per question being answered or answered in the last minutes: lets the function
-- send simultaneous questions to different models and ignore an accidental double click
create table if not exists public.ask_ai_calls (
  id          bigserial primary key,
  email       text,
  qhash       text,
  model       text,
  est_tokens  int,
  started_at  timestamptz not null default now(),
  finished_at timestamptz
);
create index if not exists ask_ai_calls_recent on public.ask_ai_calls (started_at desc);
alter table public.ask_ai_calls enable row level security;
revoke all on public.ask_ai_calls from anon, authenticated;

-- the same first question about the same PAO within a few minutes reuses the stored answer
create table if not exists public.ask_ai_cache (
  key        text primary key,
  answer     jsonb not null,
  created_at timestamptz not null default now()
);
alter table public.ask_ai_cache enable row level security;
revoke all on public.ask_ai_cache from anon, authenticated;
