-- PAO News Monitor - update 31: the daily jobs start at the agreed Malaysia times
-- Paste this whole file into Supabase > SQL Editor > New query, then press Run. Safe to run more than once.
-- (update-27.sql and the GitHub token in the Vault must already be in place - this only changes the times.)
--
--   Collect news .... every day 05:00 Malaysia time  (21:00 UTC the day before)
--   Brief ........... every day 12:00 Malaysia time  (04:00 UTC)
--
-- The brief used to have a second, backup timer on GitHub (about 12:03, often late); that timer is removed in the
-- same change so the brief is not written twice. The time here is when Supabase tells GitHub to start; the job itself
-- begins a few seconds later and Collect news takes a while to finish, so the brief (seven hours later) always reads
-- a finished collection.
-- Check it afterwards: select jobname, schedule from cron.job;

do $$
begin
  perform cron.unschedule('pao-collect') where exists (select 1 from cron.job where jobname = 'pao-collect');
  perform cron.unschedule('pao-brief')   where exists (select 1 from cron.job where jobname = 'pao-brief');
end $$;

select cron.schedule('pao-collect', '0 21 * * *', $$select public.gh_dispatch('collect.yml')$$);   -- every day 05:00 Malaysia
select cron.schedule('pao-brief',   '0 4 * * *',  $$select public.gh_dispatch('brief.yml')$$);     -- every day 12:00 Malaysia
