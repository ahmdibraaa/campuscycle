-- CampusCycle: seed. Kategori WAJIB; contoh barang opsional (butuh minimal 1 user terdaftar).
insert into public.categories (name, icon) values
 ('Buku & Diktat','📚'),('Elektronik','💻'),('Perlengkapan Kos','🛏️'),('Alat Lab & Praktikum','🔬'),
 ('Fashion & Almamater','👕'),('Alat Tulis & Gambar','✏️'),('Olahraga & Hobi','🏀'),('Lainnya','📦')
on conflict (name) do nothing;

insert into public.items (owner_id,category_id,title,description,condition,listing_type,sale_price,rent_price,contact)
select p.id,(select id from public.categories where name='Elektronik'),'Kalkulator Scientific Casio fx-991ID',
 'Masih mulus, cocok untuk kuliah kalkulus dan fisika.','Baik','BOTH',150000,5000,'WA 0812-0000-0000'
from (select id from public.profiles order by created_at limit 1) p;
insert into public.items (owner_id,category_id,title,description,condition,listing_type,contact)
select p.id,(select id from public.categories where name='Buku & Diktat'),'Diktat Struktur Data',
 'Boleh dipinjam, kembalikan maksimal 2 minggu.','Seperti baru','LEND','IG @campuscycle'
from (select id from public.profiles order by created_at limit 1) p;
