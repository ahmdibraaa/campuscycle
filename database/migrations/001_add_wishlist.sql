-- Migration: tabel wishlist. Jalankan ini di SQL Editor Supabase (sekali saja per project).
create table public.wishlist (
  user_id uuid not null references public.profiles(id) on delete cascade,
  item_id uuid not null references public.items(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (user_id, item_id)
);
alter table public.wishlist enable row level security;
create policy wishlist_rw on public.wishlist for all to authenticated
  using (user_id = auth.uid()) with check (user_id = auth.uid());