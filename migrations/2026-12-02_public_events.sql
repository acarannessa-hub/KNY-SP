-- ==================================================================
-- KNYC: meetings, events and announcements can appear on the public website.
-- Run ONCE in Supabase -> SQL Editor BEFORE deploying the matching code.
-- Safe to re-run.
--
--   is_public    shown on the public Events page
--   is_featured  shown at the top of the public Events page
--   image_path   optional photo in Supabase Storage (bucket "event-images");
--                deleted automatically once the item is over
--   show_until   announcements only: hidden from the website after this day
-- ==================================================================

begin;

alter table public.events add column if not exists is_public   boolean     not null default false;
alter table public.events add column if not exists is_featured boolean     not null default false;
alter table public.events add column if not exists image_path  varchar(255);
alter table public.events add column if not exists show_until  timestamptz;

-- Events already scheduled were made for the website, so publish them;
-- meetings stay private.
update public.events set is_public = true where kind = 'event' and is_public = false and status = 'scheduled';

create index if not exists ix_events_public on public.events (is_public, starts_at);

commit;
