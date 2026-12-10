-- PAO News Monitor - update 27: Supabase starts the jobs on time (instead of waiting for GitHub's late timer)
-- GitHub often starts scheduled jobs hours late. This makes Supabase's own scheduler (pg_cron) tell GitHub "start now",
-- the same call the Update news / Create brief buttons make. GitHub's own timers stay on as a backup.
--
-- BEFORE you run this: put the GitHub token in the Vault (so it is never written in a query).
--   Supabase > Integrations > Vault (or Database > Vault) > Add new secret
--   Name: gh_dispatch_token     Secret: the same fine-grained token the site's buttons use (this repository only, Actions: Read and write)
--   (Or in SQL Editor:  select vault.create_secret('PASTE-TOKEN-HERE', 'gh_dispatch_token');  then delete that query from your snippets.)
--
-- Then paste this whole file into Supabase > SQL Editor > New query and press Run. Safe to run more than once.
-- Times are UTC (Malaysia is 8 hours ahead). To stop one job:  select cron.unschedule('pao-collect');
-- Check it afterwards: Integrations > Cron > Jobs (run history), or  select * from cron.job_run_details order by start_time desc limit 10;

create extension if not exists pg_cron with schema pg_catalog;
create extension if not exists pg_net with schema extensions;

-- Start one workflow on GitHub (collect.yml, brief.yml, send.yml, events.yml). Returns the pg_net request id.
-- If you ever rename or move the repository, change the repo name on the line marked REPO.
create or replace function public.gh_dispatch(workflow text) returns bigint
language plpgsql security definer set search_path = '' as $$
declare
  token text;
  repo  text := 'CAPA-APAC/pao-news-monitor';   -- REPO
  rid   bigint;
begin
  if workflow not in ('collect.yml', 'brief.yml', 'send.yml', 'events.yml') then
    raise exception 'Unknown workflow %', workflow;
  end if;
  select decrypted_secret into token from vault.decrypted_secrets where name = 'gh_dispatch_token' limit 1;
  if token is null or token = '' then
    raise exception 'Add the GitHub token to the Vault first (secret name: gh_dispatch_token)';
  end if;
  select net.http_post(
    url     := 'https://api.github.com/repos/' || repo || '/actions/workflows/' || workflow || '/dispatches',
    headers := jsonb_build_object(
                 'Authorization', 'Bearer ' || token,
                 'Accept', 'application/vnd.github+json',
                 'X-GitHub-Api-Version', '2022-11-28',
                 'User-Agent', 'pao-news-monitor-cron',
                 'Content-Type', 'application/json'),
    body    := jsonb_build_object('ref', 'main'),
    timeout_milliseconds := 10000
  ) into rid;
  return rid;
end $$;

-- the sender: only when an approved brief is waiting (asked more than 2 minutes ago, so the Send now button's own start has had its chance)
create or replace function public.gh_dispatch_send_if_queued() returns void
language plpgsql security definer set search_path = '' as $$
begin
  if exists (select 1 from public.briefs
              where status = 'approved' and send_requested_at is not null and sent_at is null
                and send_requested_at < now() - interval '2 minutes') then
    perform public.gh_dispatch('send.yml');
  end if;
end $$;

-- nobody on the website can call these; only the database's own scheduler
revoke all on function public.gh_dispatch(text) from public, anon, authenticated;
revoke all on function public.gh_dispatch_send_if_queued() from public, anon, authenticated;

-- (re)create the four jobs
do $$
declare j text;
begin
  foreach j in array array['pao-collect', 'pao-brief', 'pao-events', 'pao-send'] loop
    perform cron.unschedule(j) where exists (select 1 from cron.job where jobname = j);
  end loop;
end $$;

select cron.schedule('pao-collect', '37 21 * * *', $$select public.gh_dispatch('collect.yml')$$);   -- every day 05:37 Malaysia
select cron.schedule('pao-brief',   '3 4 * * *',   $$select public.gh_dispatch('brief.yml')$$);     -- every day 12:03 Malaysia
select cron.schedule('pao-events',  '23 3 * * 4',  $$select public.gh_dispatch('events.yml')$$);    -- Thursdays 11:23 Malaysia
select cron.schedule('pao-send',    '*/5 * * * *', $$select public.gh_dispatch_send_if_queued()$$); -- every 5 minutes, only if a brief is waiting

-- TEST (run these by hand after the Vault secret is in; do not leave them in the snippet if you re-run this file):
--   select public.gh_dispatch('collect.yml');                                     -- starts a Collect news run on GitHub now
--   select status_code, content from net._http_response order by id desc limit 3;  -- 204 = GitHub accepted it
