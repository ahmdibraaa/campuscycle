-- Migration: tabel reviews. Jalankan sekali di Supabase SQL Editor.
create table public.reviews (
  id uuid primary key default gen_random_uuid(),
  request_id uuid unique not null references public.requests(id) on delete cascade,
  reviewer_id uuid not null references public.profiles(id) on delete cascade,
  reviewee_id uuid not null references public.profiles(id) on delete cascade,
  rating int not null check (rating between 1 and 5),
  comment text,
  created_at timestamptz not null default now()
);
alter table public.reviews enable row level security;
create policy reviews_read on public.reviews for select to authenticated using (true);
create policy reviews_insert on public.reviews for insert to authenticated
  with check (reviewer_id = auth.uid()
    and exists (select 1 from public.requests r where r.id = request_id
                and r.status = 'COMPLETED' and r.requester_id = auth.uid()));