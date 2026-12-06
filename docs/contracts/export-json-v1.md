# Kontrak: ekspor JSON, versi 1

| | |
|---|---|
| **Penyedia** | Alat Python: `python3 -m hamartia export` (`hamartia/export.py`) |
| **Konsumen** | Penampil web (`web/app.js`) |
| **Versi** | `format_version = 1` |
| **Skema mesin** | [`schemas/export-v1.schema.json`](schemas/export-v1.schema.json) (JSON Schema draft 2020-12) |

Dokumen ini adalah penjelasan untuk manusia. Bila ada perbedaan dengan skema mesin, anggap itu cacat dokumen dan perbaiki salah satunya.

## Ruang lingkup

Satu berkas JSON berisi seluruh cerita dalam satu database beserta anotasinya, dalam bentuk pohon yang siap ditampilkan. Kontrak ini mencakup bentuk, tipe, dan urutan data. Bentuk tampilan di luar cakupan.

## Struktur

| Objek | Kunci | Keterangan |
|---|---|---|
| **Akar** | `format_version`, `categories`, `evaluation_devices`, `arcs` | `format_version` berupa bilangan bulat |
| **Kategori** | `id`, `name`, `question`, `holds_subplots` | `holds_subplots` berupa boolean |
| **Perangkat evaluasi** | `id`, `name` | |
| **Arc** | `id`, `title`, `position`, `plots` | |
| **Plot** | `id`, `title`, `position`, `segments`, `subplots` | `segments` hanya segmen yang berinduk plot |
| **Subplot** | `id`, `title`, `segments` | |
| **Segmen** | `id`, `category_id`, `category`, `position`, `content`, `evaluations`, `soundtracks`, `characters`, `images` | `position` bertipe bilangan bulat atau `null` |
| **Evaluasi** | `device`, `excerpt` | |
| **Soundtrack** | `title`, `artist`, `association` | `association` hanya `during` atau `later` |
| **Tokoh** | `name`, `note` | `note` bertipe teks atau `null` |
| **Gambar** | `path`, `caption` | `path` diawali `media/`; `caption` bertipe teks atau `null` |

Contoh satu segmen (dari data contoh fiktif):

```json
{
  "id": 2,
  "category_id": 2,
  "category": "Orientation",
  "position": null,
  "content": "Sepeda baru dari Ayah baru seminggu jadi milik saya, dan saya bermain bola di lapangan.",
  "evaluations": [],
  "soundtracks": [
    { "title": "Lagu Contoh", "artist": "Artis Contoh", "association": "during" }
  ],
  "characters": [],
  "images": [
    { "path": "media/sd/sepeda.jpg", "caption": "Foto contoh (berkas tidak disertakan)" }
  ]
}
```

Ekspor dari database yang belum berisi cerita tetap sah: `arcs` bernilai `[]`, sedangkan `categories` dan `evaluation_devices` tetap terisi.

## Jaminan penyedia

| # | Jaminan |
|---|---|
| P1 | `format_version` selalu ada dan bertipe bilangan bulat |
| P2 | Semua kunci pada tabel struktur **selalu hadir**. Kumpulan kosong ditulis `[]`, nilai yang tidak ada ditulis `null`; kunci tidak pernah hilang |
| P3 | Urutan **deterministik**: arc dan plot menurut `position`; subplot menurut `id`; segmen tingkat plot menurut urutan `categories` lalu `id`; segmen dalam subplot menurut `position`. Dua ekspor dari data yang sama identik byte demi byte |
| P4 | Semua string adalah **teks biasa**, bukan HTML |
| P5 | `position` bernilai `null` untuk segmen berinduk plot, dan bilangan bulat untuk segmen berinduk subplot |
| P6 | Setiap segmen muncul **tepat sekali** |
| P7 | Berkas berbentuk UTF-8 dan lolos validasi terhadap skema mesin |

## Kewajiban konsumen

| # | Kewajiban |
|---|---|
| K1 | **Wajib** memeriksa `format_version` dan menolak nilai yang tidak dikenal dengan pesan yang jelas |
| K2 | **Wajib** memperlakukan semua string sebagai teks. Jangan menyisipkannya sebagai HTML (misalnya `innerHTML`) |
| K3 | **Wajib** menangani `arcs` kosong |
| K4 | **Sebaiknya** mengabaikan kunci yang tidak dikenal |
| K5 | **Sebaiknya** menampilkan segmen mengikuti urutan `categories`, dengan kategori ber-`holds_subplots = true` menampilkan subplot |
| K6 | **Sebaiknya** tidak mengasumsikan jumlah kategori tetap lima |

## Yang tidak dijamin

- **Kestabilan `id`** antar ekspor atau antar database. Jangan menyimpannya sebagai identitas permanen.
- **Keberadaan berkas gambar.** `path` hanyalah penanda.
- **Konsistensi bila database sedang ditulis proses lain saat ekspor berjalan.** Ekspor terdiri atas beberapa query terpisah tanpa transaksi bersama.
- **Format spasi dan indentasi** berkas.
- **Kesesuaian `excerpt` dengan `content`.** Evaluasi bisa basi setelah `content` diedit.

## Privasi

Berkas ekspor memuat **seluruh narasi dalam teks biasa**. Ekspor dari database pribadi tidak boleh di-commit. Yang boleh di-commit hanya ekspor dari data contoh yang fiktif, misalnya `web/data/demo.json`.

## Aturan perubahan

Mengikuti [aturan versi umum](README.md#aturan-versi-berlaku-untuk-semua-kontrak).

**Kompatibel** (versi tetap 1): menambah kunci opsional pada sebuah objek.

**Tidak kompatibel** (versi naik menjadi 2): menghapus atau mengganti nama kunci, mengubah tipe, mengubah arti nilai (misalnya makna `position`), mengubah susunan pohon, atau mengubah urutan yang dijamin pada P3.

Prosedur menaikkan versi:

1. Buat `schemas/export-v2.schema.json` dan `export-json-v2.md`. Berkas versi 1 **tidak dihapus**.
2. Penampil mendukung kedua versi selama masa transisi.
3. Catat di riwayat di bawah.

## Cara memverifikasi

```bash
pip install jsonschema
python3 -m hamartia --db demo.db export -o /tmp/ekspor.json
python3 - <<'EOF'
import json
from jsonschema import Draft202012Validator

schema = json.load(open("docs/contracts/schemas/export-v1.schema.json", encoding="utf-8"))
data = json.load(open("/tmp/ekspor.json", encoding="utf-8"))
errors = list(Draft202012Validator(schema).iter_errors(data))
print("VALID" if not errors else errors[0].message)
EOF
```

Hasil yang diharapkan: `VALID`. Skema ini diuji terhadap ekspor nyata dan terhadap varian yang sengaja dirusak: versi 2, kunci hilang, tipe salah, nilai `association` di luar daftar, dan path gambar absolut. Semuanya ditolak. Kunci tambahan yang tidak dikenal tetap diterima, sesuai K4.

## Rencana

- Perintah `export --validate` agar penyedia memeriksa dirinya sendiri.
- Membungkus ekspor dalam satu transaksi agar konsisten terhadap penulisan bersamaan.

## Riwayat perubahan

| Versi | Tanggal | Perubahan |
|---|---|---|
| 1 | 2026-12-05 | Versi awal |
