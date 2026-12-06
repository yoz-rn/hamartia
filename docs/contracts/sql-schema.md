# Kontrak: skema database

| | |
|---|---|
| **Penyedia** | Database: [`sql/schema.sql`](../../sql/schema.sql) dan [`sql/seed.sql`](../../sql/seed.sql) |
| **Konsumen** | Alat Python (`hamartia/`); kelak editor web yang membuka berkas `.db` |
| **Versi** | 1 |
| **Prasyarat** | SQLite 3.37 atau lebih baru (tabel `STRICT`) |

Rincian tabel dan kolom ada di Reference database. Dokumen ini hanya menyatakan **apa yang boleh diandalkan**.

## Ruang lingkup

**Tercakup:** nama tabel dan kolom, tipe, apakah boleh kosong, relasi foreign key, nilai data lookup, aturan yang ditegakkan database, dan view `v_segment_full`.

**Tidak tercakup:** isi data pribadi, nama dan isi trigger, serta nama index.

## Jaminan penyedia

Selama konsumen memenuhi kewajibannya (bagian berikut), database menjamin:

| # | Jaminan |
|---|---|
| J1 | Setiap `segment` memiliki **tepat satu** induk: `plot_id` atau `subplot_id`, tidak keduanya, tidak kosong semuanya |
| J2 | `segment.position` terisi **jika dan hanya jika** induknya subplot, dan unik di dalam subplot itu |
| J3 | Satu plot memiliki **paling banyak satu** segmen untuk tiap kategori Labov |
| J4 | Segmen berkategori `holds_subplots = 1` hanya berinduk subplot, dan kategori lain hanya berinduk plot |
| J5 | Saat sebuah evaluasi dimasukkan atau diubah, `excerpt`-nya ditemukan di dalam `content` segmennya |
| J6 | `image.file_path` bersifat relatif, diawali `media/`, dan tidak mengandung `..` |
| J7 | Kolom `id` setiap tabel adalah bilangan bulat positif yang unik di tabelnya |
| J8 | Nilai terbatas: `segment_soundtrack.association` hanya `during` atau `later`, dan `labov_category.holds_subplots` hanya `0` atau `1` |
| J9 | Isi data lookup mengikuti `seed.sql`: lima kategori Labov dan tujuh perangkat evaluasi awal |
| J10 | View `v_segment_full` tersedia sebagai antarmuka **baca** dengan kolom: `segment_id`, `arc`, `arc_pos`, `plot`, `plot_pos`, `subplot`, `category`, `position`, `content` |

## Kewajiban konsumen

| # | Kewajiban |
|---|---|
| K1 | **Wajib** menjalankan `PRAGMA foreign_keys = ON` pada setiap koneksi. Pengaturan ini tidak tersimpan di berkas database, dan tanpanya relasi tidak ditegakkan |
| K2 | **Wajib** memakai query berparameter, bukan menyambung teks ke dalam SQL |
| K3 | Konsumen yang menulis **wajib** membungkus operasi multi-baris dalam satu transaksi, dan memperlakukan penolakan database (misalnya `IntegrityError`) sebagai hasil yang sah, bukan sebagai gangguan |
| K4 | **Wajib** memperlakukan `labov_category` sebagai tabel baca-saja. Menambah baris di `evaluation_device` **boleh** |
| K5 | **Wajib** mengurutkan hasil dengan `ORDER BY`. Urutan baris tanpa `ORDER BY` tidak dijamin |
| K6 | **Wajib** menolak bekerja dengan SQLite di bawah versi 3.37 |
| K7 | **Sebaiknya** mengabaikan tabel dan kolom yang tidak dikenal |

## Yang tidak dijamin

- **Teks pesan error.** Jangan mengurai atau mencocokkan teksnya; tampilkan apa adanya.
- **Kestabilan `id`** antar database, atau setelah database dibangun ulang.
- **Urutan kategori Labov** selain dari `labov_category.id`. Urutannya tersirat dari urutan pengisian `seed.sql`.
- **Kebenaran `excerpt` setelah `content` diedit.** J5 hanya berlaku saat evaluasi ditulis.
- **Keberadaan berkas gambar** di `media/`. Database hanya menyimpan path.
- **Validitas tanggal.** Belum ada kolom tanggal di versi 1.
- **Nama dan isi trigger dan index.**

## Aturan perubahan

Mengikuti [aturan versi umum](README.md#aturan-versi-berlaku-untuk-semua-kontrak).

**Kompatibel** (versi tetap 1):

- menambah tabel baru;
- menambah kolom yang boleh kosong;
- menambah index;
- menambah baris `evaluation_device`.

**Tidak kompatibel** (versi naik, migrasi wajib):

- mengganti nama atau menghapus tabel atau kolom;
- mengubah tipe atau makna kolom;
- memperketat constraint sehingga data yang dulu sah kini ditolak;
- mengubah nilai yang diizinkan pada `association`;
- mengubah atau menghapus kolom pada `v_segment_full`;
- mengubah kategori Labov atau arti `holds_subplots`.

Setiap perubahan disertai berkas migrasi di `sql/migrations/` dan entri di riwayat di bawah.

## Cara memverifikasi

1. **Bangun dari nol dan periksa:**

   ```bash
   python3 -m hamartia --db /tmp/kontrak.db init
   python3 -m hamartia --db /tmp/kontrak.db check
   ```

   Semua baris harus `[ OK ]`.

2. **Uji pelanggaran** (J1 sampai J6). Setiap perintah berikut harus ditolak. Jalankan lewat `sqlite3 -cmd "PRAGMA foreign_keys = ON;" /tmp/kontrak.db` setelah memuat `sql/sample_data.sql`:

   ```sql
   INSERT INTO segment (category_id, plot_id, content) VALUES (3, 1, 'x');                  -- J4
   INSERT INTO segment (category_id, plot_id, content) VALUES (1, 1, 'Abstract kedua');     -- J3
   INSERT INTO evaluation (segment_id, device_id, excerpt) VALUES (1, 2, 'tidak ada');      -- J5
   INSERT INTO image (segment_id, file_path) VALUES (1, '../rahasia.jpg');                  -- J6
   ```

3. **Bandingkan struktur** database Anda dengan hasil bangun dari nol memakai skrip di How-to database ("Memastikan schema.sql sama dengan database").

## Rencana

- **Penanda versi di dalam berkas database** memakai `PRAGMA user_version`, supaya konsumen dapat menolak berkas dengan versi skema yang tidak dikenal. Belum diterapkan.

## Riwayat perubahan

| Versi | Tanggal | Perubahan |
|---|---|---|
| 1 | 2026-12-05 | Versi awal yang didokumentasikan: 13 tabel dan satu view |
