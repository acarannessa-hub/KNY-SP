-- ==================================================================
-- KNYC: clear all finance records before importing the treasurer's real files.
-- Run ONCE in Supabase -> SQL Editor. Confirmed by the organization on 2026-12-02.
--
-- DELETES every row in: fundraising, sponsorships, membership_fees, expenses, dues.
-- KEEPS: members, portal accounts (profiles), events, notifications, exports,
--        and the audit log (which is append-only and records this clean-up).
--
-- After running: open the portal's Finance page and press "Resync" so the
-- Google Sheet copy is emptied too.
-- ==================================================================

begin;

-- one audit entry describing what was cleared, with the row counts
insert into public.audit_log (user_email, action, entity, summary, before)
select
    'database clean-up (SQL Editor)',
    'clear',
    'finance',
    'Cleared all finance records before importing the real treasurer files',
    jsonb_build_object(
        'fundraising',     (select count(*) from public.fundraising),
        'sponsorships',    (select count(*) from public.sponsorships),
        'membership_fees', (select count(*) from public.membership_fees),
        'expenses',        (select count(*) from public.expenses),
        'dues',            (select count(*) from public.dues)
    );

delete from public.dues;
delete from public.membership_fees;
delete from public.sponsorships;
delete from public.expenses;
delete from public.fundraising;

commit;

-- Check: all five should show 0.
select 'fundraising' as ledger, count(*) from public.fundraising
union all select 'sponsorships', count(*) from public.sponsorships
union all select 'membership_fees', count(*) from public.membership_fees
union all select 'expenses', count(*) from public.expenses
union all select 'dues', count(*) from public.dues;
