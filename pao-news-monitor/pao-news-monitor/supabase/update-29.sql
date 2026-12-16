-- PAO News Monitor - update 29: feedback messages are also emailed to events@capa-apac.org
-- Paste this whole file into Supabase > SQL Editor > New query, then press Run. Safe to run more than once.
--
-- The "Send brief" job (every 4 hours, or Actions > Send brief > Run workflow) now emails each new feedback
-- message to events@capa-apac.org from the monitor's Gmail account. If an email fails it stays unsent and is
-- tried again at the next check. Admin tab > Feedback and requests shows which messages have been emailed.
-- Messages sent before this update are emailed once, on the first run.

alter table public.feedback add column if not exists emailed_at timestamptz;
alter table public.feedback add column if not exists email_error text;
create index if not exists feedback_unsent_idx on public.feedback (created_at) where emailed_at is null;

-- the admin list now also says whether the email went out
drop function if exists public.list_feedback();
create or replace function public.list_feedback()
returns table (id bigint, created_at timestamptz, email text, kind text, message text, status text,
               handled_by text, handled_at timestamptz, emailed_at timestamptz, email_error text)
language plpgsql stable security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'Only admins can read feedback'; end if;
  return query
    select f.id, f.created_at, f.email, f.kind, f.message, f.status, f.handled_by, f.handled_at, f.emailed_at, f.email_error
      from feedback f
     order by (f.status = 'new') desc, f.created_at desc
     limit 500;
end $$;
revoke all on function public.list_feedback() from anon, public;
grant execute on function public.list_feedback() to authenticated;
