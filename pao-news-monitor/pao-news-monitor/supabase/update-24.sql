-- PAO News Monitor - update 24: remember who has agreed to the terms of use
-- Paste this whole file into Supabase > SQL Editor > New query, then press Run. Safe to run more than once.
--
-- After signing in, a person must tick "I agree to the terms of use and the privacy page" before they can use the tool.
-- This stores that agreement (who, which version of the terms, when) so it is only asked once per version.
-- When the terms change, the version string in web/app.js (TERMS_VERSION) and web/terms.html is bumped and everyone is asked again.
-- A row is deleted with the person's account. Nobody can read or write the table directly; people go through the two
-- functions below and only ever see their own agreement.
--
-- Until this file is run, the website still asks, and remembers the answer in that browser only.

create table if not exists public.terms_acceptances (
  user_id     uuid not null references auth.users(id) on delete cascade,
  email       text,
  version     text not null,
  accepted_at timestamptz not null default now(),
  primary key (user_id, version)
);
alter table public.terms_acceptances enable row level security;
revoke all on public.terms_acceptances from anon, authenticated;   -- only through the functions below

-- the newest version of the terms the signed-in person has agreed to (null = never)
create or replace function public.my_terms_version() returns text
language sql stable security definer set search_path = public as $$
  select version from terms_acceptances where user_id = auth.uid() order by accepted_at desc, version desc limit 1
$$;
revoke all on function public.my_terms_version() from anon, public;
grant execute on function public.my_terms_version() to authenticated;

-- record that the signed-in person agrees to this version
create or replace function public.accept_terms(v text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if auth.uid() is null then raise exception 'Sign in first'; end if;
  if coalesce(trim(v), '') = '' or length(v) > 40 then raise exception 'Missing terms version'; end if;
  insert into terms_acceptances (user_id, email, version)
  values (auth.uid(), lower(auth.jwt() ->> 'email'), trim(v))
  on conflict (user_id, version) do nothing;
end $$;
revoke all on function public.accept_terms(text) from anon, public;
grant execute on function public.accept_terms(text) to authenticated;
