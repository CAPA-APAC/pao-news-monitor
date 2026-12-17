-- PAO News Monitor - update 32: the brief is weekly (Mondays, 12:00 Malaysia time)
-- Paste this whole file into Supabase > SQL Editor > New query, then press Run. Safe to run more than once.
-- (update-27.sql and the GitHub token in the Vault must already be in place - this only changes the day.)
--
--   Collect news .... still every day 05:00 Malaysia time  (unchanged, update-31)
--   Brief ........... now every MONDAY 12:00 Malaysia time (04:00 UTC), covering the past 7 days
--
-- Until this is run the brief keeps being drafted every day, covering one day (update-31).
-- Check it afterwards: select jobname, schedule from cron.job;   (pao-brief should read 0 4 * * 1)

do $$
begin
  perform cron.unschedule('pao-brief') where exists (select 1 from cron.job where jobname = 'pao-brief');
end $$;

select cron.schedule('pao-brief', '0 4 * * 1', $$select public.gh_dispatch('brief.yml')$$);   -- Mondays 12:00 Malaysia
