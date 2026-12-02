## Getting Started

Panduan ini membangun database contoh (`demo.db`) berisi data fiktif,
lalu mencoba query dan aturan-aturannya. Waktu: sekitar 10 menit.

### Prasyarat

SQLite 3.37 atau lebih baru (skema memakai tabel `STRICT`).

```bash
sqlite3 --version
```

### 1. Siapkan proyek

```bash
git clone <URL-repositori>
cd <nama-repositori>
```

### 2. Bangun database dari nol

```bash
sqlite3 -bail demo.db < sql/schema.sql
sqlite3 -bail demo.db < sql/seed.sql
sqlite3 -bail demo.db < sql/sample_data.sql
```

Tidak ada keluaran berarti berhasil. Opsi `-bail` menghentikan proses
saat ada error. Jika gagal, hapus `demo.db` (`rm demo.db`) lalu ulangi.

### 3. Periksa hasilnya

```bash
sqlite3 demo.db "PRAGMA integrity_check;"
```

Hasil yang diharapkan: `ok`

```bash
sqlite3 demo.db "SELECT id, name, holds_subplots FROM labov_category;"
```

Hasil yang diharapkan:

```
1|Abstract|0
2|Orientation|0
3|Complicating Action|1
4|Resolution|0
5|Coda|0
```

### 4. Jalankan query contoh

```bash
sqlite3 -header -column demo.db < sql/queries.sql
```

Query pertama menampilkan seluruh cerita contoh berurutan. Query 3, 7,
dan 9 sengaja kosong: itu pemeriksaan integritas yang lolos.

### 5. Buka shell interaktif

```bash
sqlite3 -cmd "PRAGMA foreign_keys = ON;" demo.db
```

Foreign key di SQLite **tidak aktif secara bawaan** dan berlaku per
koneksi, jadi opsi `-cmd` ini perlu dipakai setiap kali Anda membuka
database. (Alasannya: lihat bagian Explanation.)

### 6. Coba langgar aturannya

Di dalam shell tadi, setiap perintah berikut harus ditolak:

```sql
-- Complicating Action harus berada di subplot, bukan di plot
INSERT INTO segment (category_id, plot_id, content) VALUES (3, 1, 'Aksi di level plot');
-- Runtime error: Kategori ini harus berada di subplot (19)

-- Plot harus menunjuk arc yang ada
INSERT INTO plot (arc_id, title, position) VALUES (99, 'Plot yatim', 1);
-- Runtime error: FOREIGN KEY constraint failed (19)

-- excerpt harus potongan nyata dari isi segmen
INSERT INTO evaluation (segment_id, device_id, excerpt) VALUES (1, 2, 'kalimat yang tidak ada');
-- Runtime error: excerpt tidak ditemukan di content segmen (19)
```

Keluar dengan `.quit`.

### Selanjutnya

- Memakai database sendiri: bangun `story.db` dengan langkah 2, tanpa
  `demo.sql` (lihat How-to).
- Memahami struktur: lihat Reference dan ERD.
- Memahami alasan desain: lihat Explanation.