-- CampusCycle: schema. Jalankan PERTAMA di Supabase SQL Editor.
create extension if not exists pgcrypto;

create table public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  full_name text not null default 'Mahasiswa',
  created_at timestamptz not null default now()
);
create table public.categories (
  id serial primary key,
  name text unique not null,
  icon text not null default '📦'
);
create table public.items (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references public.profiles(id) on delete cascade,
  category_id int not null references public.categories(id),
  title text not null check (length(trim(title)) > 0),
  description text not null check (length(trim(description)) > 0),
  condition text not null default 'Baik',
  listing_type text not null check (listing_type in ('SALE','RENT','BOTH','LEND')), -- BOTH = jual & sewa
  sale_price numeric(12,0) check (sale_price >= 0),
  rent_price numeric(12,0) check (rent_price >= 0),                                  -- per hari
  contact text,
  image_path text,
  status text not null default 'AVAILABLE' check (status in ('AVAILABLE','LOANED','SOLD')),
  created_at timestamptz not null default now(),
  check (listing_type not in ('SALE','BOTH') or sale_price is not null),
  check (listing_type not in ('RENT','BOTH') or rent_price is not null)
);
create table public.requests (
  id uuid primary key default gen_random_uuid(),
  item_id uuid not null references public.items(id) on delete cascade,
  requester_id uuid not null references public.profiles(id) on delete cascade,
  owner_id uuid not null references public.profiles(id) on delete cascade,
  request_type text not null check (request_type in ('BUY','RENT','BORROW')),
  status text not null default 'PENDING'
    check (status in ('PENDING','ACCEPTED','REJECTED','CANCELLED','COMPLETED')),
  start_date date, due_date date, message text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  check (request_type = 'BUY' or (start_date is not null and due_date is not null and due_date >= start_date))
);
create table public.borrowings (
  id uuid primary key default gen_random_uuid(),
  request_id uuid unique not null references public.requests(id) on delete cascade,
  item_id uuid not null references public.items(id) on delete cascade,
  borrower_id uuid not null references public.profiles(id) on delete cascade,
  owner_id uuid not null references public.profiles(id) on delete cascade,
  start_date date not null, due_date date not null,
  returned_at timestamptz,
  status text not null default 'ONGOING' check (status in ('ONGOING','OVERDUE','RETURNED'))
);
-- Anti transaksi ganda
create unique index one_accepted_per_item on public.requests(item_id) where status = 'ACCEPTED';
create unique index one_pending_per_user_item on public.requests(item_id, requester_id) where status = 'PENDING';
create index idx_items_list on public.items(status, created_at desc);
create index idx_items_category on public.items(category_id);
create index idx_req_owner on public.requests(owner_id, status);
create index idx_req_requester on public.requests(requester_id);
create index idx_borrow_owner on public.borrowings(owner_id, status);
create index idx_borrow_borrower on public.borrowings(borrower_id, status);

-- Profil otomatis saat user mendaftar (password dikelola Supabase Auth)
create function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles(id, full_name)
  values (new.id, coalesce(nullif(new.raw_user_meta_data->>'full_name',''), 'Mahasiswa'));
  return new;
end $$;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- Validasi request saat insert (tidak bisa dipalsukan dari client)
create function public.validate_request() returns trigger
language plpgsql security definer set search_path = public as $$
declare it public.items%rowtype;
begin
  select * into it from public.items where id = new.item_id;
  if not found or it.status <> 'AVAILABLE' then raise exception 'Barang tidak tersedia.'; end if;
  if it.owner_id = auth.uid() then raise exception 'Tidak bisa mengajukan request ke barang sendiri.'; end if;
  if (new.request_type = 'BUY'    and it.listing_type not in ('SALE','BOTH'))
  or (new.request_type = 'RENT'   and it.listing_type not in ('RENT','BOTH'))
  or (new.request_type = 'BORROW' and it.listing_type <> 'LEND') then
    raise exception 'Tipe request tidak sesuai dengan listing.';
  end if;
  new.owner_id := it.owner_id; new.requester_id := auth.uid(); new.status := 'PENDING';
  return new;
end $$;
create trigger trg_validate_request before insert on public.requests
  for each row execute function public.validate_request();

-- Terima/tolak: atomik, mengunci baris barang agar tidak ada transaksi ganda
create function public.respond_request(p_request uuid, p_accept boolean) returns void
language plpgsql security definer set search_path = public as $$
declare r public.requests%rowtype; it public.items%rowtype;
begin
  select * into r from public.requests where id = p_request for update;
  if not found or r.owner_id <> auth.uid() then raise exception 'Request bukan milik Anda.'; end if;
  if r.status <> 'PENDING' then raise exception 'Request sudah diproses.'; end if;
  if not p_accept then
    update public.requests set status='REJECTED', updated_at=now() where id = r.id; return;
  end if;
  select * into it from public.items where id = r.item_id for update;
  if it.status <> 'AVAILABLE' then raise exception 'Barang sudah tidak tersedia.'; end if;
  if r.request_type = 'BUY' then
    update public.requests set status='COMPLETED', updated_at=now() where id = r.id;
    update public.items set status='SOLD' where id = it.id;
  else
    update public.requests set status='ACCEPTED', updated_at=now() where id = r.id;
    update public.items set status='LOANED' where id = it.id;
    insert into public.borrowings(request_id,item_id,borrower_id,owner_id,start_date,due_date)
    values (r.id,it.id,r.requester_id,r.owner_id,r.start_date,r.due_date);
  end if;
  update public.requests set status='REJECTED', updated_at=now()
   where item_id = it.id and status='PENDING' and id <> r.id;
end $$;

create function public.cancel_request(p_request uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  update public.requests set status='CANCELLED', updated_at=now()
   where id = p_request and requester_id = auth.uid() and status = 'PENDING';
  if not found then raise exception 'Request tidak bisa dibatalkan.'; end if;
end $$;

create function public.return_item(p_borrowing uuid) returns void
language plpgsql security definer set search_path = public as $$
declare b public.borrowings%rowtype;
begin
  select * into b from public.borrowings where id = p_borrowing for update;
  if not found or b.owner_id <> auth.uid() then raise exception 'Peminjaman bukan milik Anda.'; end if;
  if b.status = 'RETURNED' then raise exception 'Sudah dikembalikan.'; end if;
  update public.borrowings set status='RETURNED', returned_at=now() where id = b.id;
  update public.requests set status='COMPLETED', updated_at=now() where id = b.request_id;
  update public.items set status='AVAILABLE' where id = b.item_id;
end $$;

create function public.refresh_overdue() returns void
language sql security definer set search_path = public as $$
  update public.borrowings set status='OVERDUE' where status='ONGOING' and due_date < current_date;
$$;
