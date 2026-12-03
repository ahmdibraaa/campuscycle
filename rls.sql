-- CampusCycle: RLS + Storage. Jalankan KEDUA setelah schema.sql.
alter table public.profiles   enable row level security;
alter table public.categories enable row level security;
alter table public.items      enable row level security;
alter table public.requests   enable row level security;
alter table public.borrowings enable row level security;

create policy profiles_read  on public.profiles for select to authenticated using (true);
create policy profiles_write on public.profiles for update to authenticated using (id = auth.uid()) with check (id = auth.uid());
create policy cat_read       on public.categories for select using (true);

create policy items_read   on public.items for select to authenticated using (true);
create policy items_insert on public.items for insert to authenticated with check (owner_id = auth.uid());
create policy items_update on public.items for update to authenticated using (owner_id = auth.uid()) with check (owner_id = auth.uid());
create policy items_delete on public.items for delete to authenticated using (owner_id = auth.uid() and status <> 'LOANED');
-- status barang hanya diubah lewat fungsi transaksi, bukan langsung oleh client
revoke update on public.items from authenticated;
grant update (category_id,title,description,condition,listing_type,sale_price,rent_price,contact,image_path)
  on public.items to authenticated;

create policy req_read   on public.requests for select to authenticated using (requester_id = auth.uid() or owner_id = auth.uid());
create policy req_insert on public.requests for insert to authenticated with check (requester_id = auth.uid());
-- tidak ada policy update/delete pada requests: perubahan status hanya via RPC
create policy borrow_read on public.borrowings for select to authenticated using (borrower_id = auth.uid() or owner_id = auth.uid());

revoke execute on function public.respond_request(uuid,boolean), public.cancel_request(uuid),
  public.return_item(uuid), public.refresh_overdue() from public, anon;
grant execute on function public.respond_request(uuid,boolean), public.cancel_request(uuid),
  public.return_item(uuid), public.refresh_overdue() to authenticated;

-- Storage: bucket publik (baca), tulis hanya ke folder milik sendiri, maks 2MB, hanya gambar
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('item-images','item-images', true, 2097152, array['image/jpeg','image/png','image/webp'])
on conflict (id) do nothing;
create policy img_read   on storage.objects for select using (bucket_id = 'item-images');
create policy img_insert on storage.objects for insert to authenticated
  with check (bucket_id = 'item-images' and (storage.foldername(name))[1] = auth.uid()::text);
create policy img_update on storage.objects for update to authenticated
  using (bucket_id = 'item-images' and (storage.foldername(name))[1] = auth.uid()::text);
create policy img_delete on storage.objects for delete to authenticated
  using (bucket_id = 'item-images' and (storage.foldername(name))[1] = auth.uid()::text);
