# Kontrak antar lapisan

Hamartia terdiri atas tiga lapisan dan **dua batas** di antaranya. Setiap batas punya satu kontrak tertulis.

```
┌─────────────────┐   Kontrak SQL     ┌─────────────────┐   Kontrak JSON v1    ┌──────────────┐
│ Database SQLite │ ────────────────► │ Alat Python     │ ───────────────────► │ Penampil web │
│ sql/            │   skema database  │ hamartia/       │   `hamartia export`  │ web/         │
└─────────────────┘                   └─────────────────┘                      └──────────────┘
```

Pada rencana pengembangan berikutnya, editor web akan membuka berkas `.db` langsung sehingga ia menjadi konsumen kontrak SQL juga.

## Apa itu dokumen kontrak

Dokumen kontrak menyatakan **apa yang dijanjikan** sebuah lapisan kepada lapisan lain, dan **apa yang boleh diandalkan** oleh lapisan penerima. Pihak yang menyediakan disebut **penyedia**, dan pihak yang memakainya disebut **konsumen**. Tujuannya agar kedua sisi dapat diubah secara terpisah tanpa saling merusak.

Kontrak berbeda dari Reference:

| | Reference | Kontrak |
|---|---|---|
| Pertanyaan yang dijawab | Seperti apa sistem ini? | Apa yang boleh saya andalkan, dan apa yang tidak? |
| Sifat | Deskriptif | Normatif: ada kewajiban dan jaminan |
| Perubahan | Mengikuti sistem | Dikelola dengan aturan versi |
| Pembaca utama | Siapa pun yang mencari fakta | Pengembang lapisan di seberang batas |

Contoh yang sejenis di dunia lain: spesifikasi API HTTP, definisi protokol antar-layanan, dan JSON Schema untuk format pertukaran data.

## Daftar kontrak

| Kontrak | Penyedia | Konsumen | Versi | Berkas |
|---|---|---|---|---|
| [Skema database](sql-schema.md) | Database (`sql/schema.sql`, `sql/seed.sql`) | Alat Python; kelak editor web | 1 | `sql-schema.md` |
| [Ekspor JSON](export-json-v1.md) | Alat Python (`hamartia export`) | Penampil web | 1 | `export-json-v1.md`, [`schemas/export-v1.schema.json`](schemas/export-v1.schema.json) |

## Istilah

| Kata | Arti |
|---|---|
| **wajib** | Pelanggaran membuat sistem salah atau tidak aman |
| **sebaiknya** | Ada alasan kuat, tetapi ada pengecualian yang wajar |
| **boleh** | Pilihan bebas |
| **tidak dijamin** | Penyedia tidak berjanji; konsumen tidak boleh mengandalkannya |

## Bagian standar setiap kontrak

1. **Pihak dan ruang lingkup**: siapa penyedia, siapa konsumen, apa yang tercakup.
2. **Jaminan penyedia**: hal yang selalu benar.
3. **Kewajiban konsumen**: hal yang wajib dilakukan konsumen agar jaminan berlaku.
4. **Yang tidak dijamin**: hal yang tampak stabil tetapi bukan janji.
5. **Aturan perubahan**: perubahan mana yang kompatibel dan mana yang tidak.
6. **Cara memverifikasi**: bagaimana memeriksa bahwa kontrak dipenuhi.
7. **Riwayat perubahan**.

## Aturan versi (berlaku untuk semua kontrak)

- **Perubahan kompatibel**: menambah sesuatu yang boleh diabaikan konsumen lama, misalnya kunci opsional, tabel baru, atau kolom yang boleh kosong. **Tidak menaikkan versi.**
- **Perubahan tidak kompatibel**: menghapus atau mengganti nama, mengubah tipe, mengubah arti, atau memperketat aturan sehingga data yang dulu sah kini ditolak. **Menaikkan versi**, disertai migrasi atau dokumen kontrak versi baru, dan diumumkan di riwayat perubahan.
- Konsumen **wajib menolak versi yang tidak dikenalnya** dengan pesan yang jelas, bukan menebak.
- Konsumen **sebaiknya mengabaikan** kunci, tabel, atau kolom yang tidak dikenalnya.
- Kontrak versi lama tidak dihapus selama masih ada konsumen yang memakainya.

## Menguji kontrak

Kontrak yang tidak diuji akan menyimpang pelan-pelan. Dua pengujian yang dipakai:

- **Kontrak SQL**: bangun database dari nol dari `schema.sql` dan `seed.sql`, lalu jalankan `python3 -m hamartia check` dan uji pelanggaran aturan (lihat bagian verifikasi di kontrak SQL).
- **Kontrak JSON**: validasi hasil ekspor terhadap JSON Schema.

```bash
pip install jsonschema
python3 - <<'EOF'
import json
from jsonschema import Draft202012Validator

schema = json.load(open("docs/contracts/schemas/export-v1.schema.json", encoding="utf-8"))
data = json.load(open("web/data/demo.json", encoding="utf-8"))
errors = list(Draft202012Validator(schema).iter_errors(data))
print("VALID" if not errors else errors[0].message)
EOF
```

## Menambah kontrak baru

Salin struktur tujuh bagian di atas. Mulailah dari pertanyaan: *apa yang boleh diandalkan lapisan seberang, dan apa yang akan merusak mereka bila berubah?* Jaminan yang tidak bisa diuji sebaiknya dipindahkan ke bagian "tidak dijamin".
