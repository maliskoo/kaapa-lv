-- Problem reports from the "Ziņot par kļūdu" form on kaapa.lv.
-- Run once in the Supabase SQL editor. Visitors may only add reports; reading and
-- closing them needs the admin key, whose SHA-256 is stored in kaapa_admin.

create extension if not exists pgcrypto with schema extensions;

create table if not exists public.kaapa_reports (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  kind text not null check (kind in ('match','price','stock','link','size','photo','cat','broken','search','photosearch','shop','other')),
  text text check (char_length(text) <= 1000),
  product text check (char_length(product) <= 40),
  product_name text check (char_length(product_name) <= 200),
  page text check (char_length(page) <= 300),
  lang text check (char_length(lang) <= 5),
  agent text check (char_length(agent) <= 200),
  status text not null default 'new' check (status in ('new','done'))
);
alter table public.kaapa_reports enable row level security;
grant insert on public.kaapa_reports to anon;   -- needed when new tables are not exposed to the API automatically
drop policy if exists "visitors can send reports" on public.kaapa_reports;
create policy "visitors can send reports" on public.kaapa_reports
  for insert to anon with check (status = 'new');

create table if not exists public.kaapa_admin (hash text primary key);
alter table public.kaapa_admin enable row level security;   -- no policies: not readable from outside

create or replace function public.kaapa_key_ok(k text) returns boolean
language sql security definer set search_path = public, extensions as $$
  select exists (select 1 from kaapa_admin where hash = encode(digest(k, 'sha256'), 'hex'));
$$;

create or replace function public.kaapa_reports_list(k text) returns setof public.kaapa_reports
language sql security definer set search_path = public, extensions as $$
  select * from kaapa_reports where kaapa_key_ok(k) order by created_at desc limit 500;
$$;

create or replace function public.kaapa_report_set(k text, rid bigint, st text) returns void
language sql security definer set search_path = public, extensions as $$
  update kaapa_reports set status = st where id = rid and st in ('new','done') and kaapa_key_ok(k);
$$;

revoke all on function public.kaapa_key_ok(text), public.kaapa_reports_list(text), public.kaapa_report_set(text, bigint, text) from public;
grant execute on function public.kaapa_key_ok(text), public.kaapa_reports_list(text), public.kaapa_report_set(text, bigint, text) to anon;

-- Then add the admin key's hash (the key itself is pasted only into admin.html):
-- insert into public.kaapa_admin values ('<sha256 of the key>');
