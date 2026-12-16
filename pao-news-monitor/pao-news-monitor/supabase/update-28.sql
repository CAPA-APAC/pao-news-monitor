-- PAO News Monitor - update 28: "Submit feedback" messages, and shorter, priority-based retention
-- Paste this whole file into Supabase > SQL Editor > New query, then press Run. Safe to run more than once.
--
-- 1. FEEDBACK. Anyone signed in can send feedback, report a problem, make a privacy request, or pass on an objection from
--    a member organisation (account menu > Submit feedback). Messages are stored here and only admins can read them
--    (Admin > Feedback). Nobody can read or write the table directly; people go through the three functions below.
--    A person can send at most 10 messages a day.
--
-- 2. RETENTION. The automatic clean-up (run by the collector after every collection) now keeps things for as long as they
--    are useful and no longer. It replaces the rules of update 12. The numbers are in one place, below, so they are easy to
--    change: edit the intervals and run this file again.
--
--      Removed items ................ 30 days after removal
--      No relevance / untagged ...... 6 months after first seen
--      Low priority ................. 12 months
--      Medium priority .............. 24 months
--      High priority ................ 60 months (5 years)
--      Items cited in a brief ....... kept for as long as the brief exists
--      Briefs ....................... 60 months
--      Ask AI conversations ......... 12 months after they started
--      AI usage counters ............ 24 months
--      Feedback messages ............ 12 months after they are marked done (36 months at the latest)
--
--    A deleted item's fingerprint stays in seen_items, so the same story is not collected again.

-- ---------- feedback ----------
create table if not exists public.feedback (
  id         bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  user_id    uuid references auth.users(id) on delete set null,
  email      text,
  kind       text not null check (kind in ('feedback', 'problem', 'privacy', 'pao')),
  message    text not null check (char_length(message) between 3 and 4000),
  status     text not null default 'new' check (status in ('new', 'done')),
  handled_by text,
  handled_at timestamptz
);
create index if not exists feedback_status_idx on public.feedback (status, created_at desc);
alter table public.feedback enable row level security;
revoke all on public.feedback from anon, authenticated;     -- only through the functions below

-- send a message (any signed-in person)
create or replace function public.submit_feedback(k text, m text) returns void
language plpgsql security definer set search_path = public as $$
declare msg text := trim(coalesce(m, ''));
begin
  if auth.uid() is null then raise exception 'Sign in first'; end if;
  if k is null or k not in ('feedback', 'problem', 'privacy', 'pao') then raise exception 'Choose what the message is about'; end if;
  if char_length(msg) < 3 then raise exception 'Write a few words first'; end if;
  if char_length(msg) > 4000 then raise exception 'Please keep it under 4000 characters'; end if;
  if (select count(*) from feedback where user_id = auth.uid() and created_at > now() - interval '1 day') >= 10 then
    raise exception 'You have sent several messages today - please try again tomorrow, or email events@capa-apac.org';
  end if;
  insert into feedback (user_id, email, kind, message)
  values (auth.uid(), lower(auth.jwt() ->> 'email'), k, msg);
end $$;
revoke all on function public.submit_feedback(text, text) from anon, public;
grant execute on function public.submit_feedback(text, text) to authenticated;

-- read the messages (admins only): new ones first
drop function if exists public.list_feedback();   -- (update-29 adds columns to it; this keeps a re-run of this file working)
create or replace function public.list_feedback()
returns table (id bigint, created_at timestamptz, email text, kind text, message text, status text, handled_by text, handled_at timestamptz)
language plpgsql stable security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'Only admins can read feedback'; end if;
  return query
    select f.id, f.created_at, f.email, f.kind, f.message, f.status, f.handled_by, f.handled_at
      from feedback f
     order by (f.status = 'new') desc, f.created_at desc
     limit 500;
end $$;
revoke all on function public.list_feedback() from anon, public;
grant execute on function public.list_feedback() to authenticated;

-- mark a message done (or back to new) (admins only)
create or replace function public.set_feedback_status(fid bigint, s text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'Only admins can update feedback'; end if;
  if s is null or s not in ('new', 'done') then raise exception 'Unknown status'; end if;
  update feedback
     set status = s,
         handled_by = case when s = 'done' then lower(auth.jwt() ->> 'email') else null end,
         handled_at = case when s = 'done' then now() else null end
   where id = fid;
end $$;
revoke all on function public.set_feedback_status(bigint, text) from anon, public;
grant execute on function public.set_feedback_status(bigint, text) to authenticated;

-- ---------- retention ----------
create or replace function public.purge_old_items() returns int
language plpgsql security definer set search_path = public as $$
declare n int;
begin
  -- briefs first, so the items they cite are released when the brief goes
  delete from briefs where created_at < now() - interval '60 months';
  delete from ask_ai_threads where started_at < now() - interval '12 months';
  if to_regclass('public.ai_usage') is not null then
    delete from ai_usage where at < now() - interval '24 months';
  end if;
  delete from feedback where (status = 'done' and handled_at < now() - interval '12 months')
                          or created_at < now() - interval '36 months';

  drop table if exists _purge;
  create temp table _purge on commit drop as
    select i.id, i.pao_id from items i
     where (
            (i.removed_at is not null and i.removed_at < now() - interval '30 days')
         or (i.removed_at is null and (
                (coalesce(i.relevance, 'none') = 'none' and i.first_seen_at < now() - interval '6 months')
             or (i.relevance = 'low'    and i.first_seen_at < now() - interval '12 months')
             or (i.relevance = 'medium' and i.first_seen_at < now() - interval '24 months')
             or (i.relevance = 'high'   and i.first_seen_at < now() - interval '60 months')))
           )
       and not exists (select 1 from briefs b, jsonb_array_elements(coalesce(b.sources, '[]'::jsonb)) s
                        where s ->> 'item_id' = i.id);
  insert into seen_items (id, pao_id) select id, pao_id from _purge on conflict do nothing;
  delete from items where id in (select id from _purge);
  get diagnostics n = row_count;
  return n;
end $$;
revoke all on function public.purge_old_items() from anon, authenticated, public;
grant execute on function public.purge_old_items() to service_role;
