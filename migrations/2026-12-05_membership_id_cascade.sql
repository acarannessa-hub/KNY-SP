-- ==================================================================
-- KNYC: let a member's ID be changed on the Members page.
-- Run ONCE in Supabase -> SQL Editor (project KNYC-Website). Safe to re-run.
--
-- Every link to members.membership_id (portal accounts, membership-fee payments,
-- dues) is re-created with ON UPDATE CASCADE, so changing a member's ID moves
-- their account, payments and dues along with it. Deleting a member that still
-- has records stays blocked (ON DELETE RESTRICT), as before.
-- ==================================================================

do $$
declare
    fk record;
begin
    for fk in
        select c.conname,
               c.conrelid::regclass as child_table,
               a.attname           as child_column
        from pg_constraint c
        join pg_attribute a on a.attrelid = c.conrelid and a.attnum = c.conkey[1]
        where c.contype = 'f'
          and c.confrelid = 'public.members'::regclass
          and array_length(c.conkey, 1) = 1
          and (select attname from pg_attribute
               where attrelid = c.confrelid and attnum = c.confkey[1]) = 'membership_id'
    loop
        execute format('alter table %s drop constraint %I', fk.child_table, fk.conname);
        execute format(
            'alter table %s add constraint %I foreign key (%I) references public.members (membership_id) '
            'on update cascade on delete restrict',
            fk.child_table, fk.conname, fk.child_column);
        raise notice 'Re-created % on % (%)', fk.conname, fk.child_table, fk.child_column;
    end loop;
end $$;

-- Check: every row should say CASCADE (c = cascade) in update_rule.
select c.conname, c.conrelid::regclass as table_name,
       case c.confupdtype when 'c' then 'CASCADE' else c.confupdtype::text end as update_rule
from pg_constraint c
where c.contype = 'f' and c.confrelid = 'public.members'::regclass;
