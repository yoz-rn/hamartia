-- id kategori mengikuti urutan seed.sql: 1=Abstract, 2=Orientation,
-- 3=Complicating Action, 4=Resolution, 5=Coda.
-- id segmen mengikuti urutan INSERT (1 sampai 7).

INSERT INTO arc (title, position) VALUES ('SD', 1);
INSERT INTO plot (arc_id, title, position) VALUES (1, 'Sepeda yang hilang', 10);
INSERT INTO subplot (plot_id, title) VALUES (1, 'Mencari sepeda');

-- Segmen tingkat plot: tanpa position, satu per kategori
INSERT INTO segment (category_id, plot_id, content) VALUES
  (1, 1, 'Ada satu sore di kelas 3 SD yang tidak pernah saya lupakan.'),
  (2, 1, 'Sepeda baru dari Ayah baru seminggu jadi milik saya, dan saya bermain bola di lapangan.'),
  (4, 1, 'Ibu Budi menyuruhnya mengembalikan sepeda, dan Ayah hanya menepuk bahu saya.'),
  (5, 1, 'Sejak itu sepeda saya selalu dikunci.');

-- Complicating Action: wajib di subplot, dengan position
INSERT INTO segment (category_id, subplot_id, position, content) VALUES
  (3, 1, 10, 'Saya bermain bola sampai lupa waktu.'),
  (3, 1, 20, 'Ketika menoleh, sepeda itu tidak ada lagi.'),
  (3, 1, 30, 'Saya mencari, mencari, mencari ke seluruh kampung.');

  -- Evaluation: excerpt harus potongan nyata dari content segmennya
INSERT INTO evaluation (segment_id, device_id, excerpt) VALUES
  (1, 2, 'tidak pernah saya lupakan'),
  (6, 2, 'tidak ada lagi'),
  (7, 4, 'mencari, mencari, mencari');

INSERT INTO artist (name) VALUES ('Artis Contoh');
INSERT INTO soundtrack (title, artist_id) VALUES ('Lagu Contoh', 1);
INSERT INTO segment_soundtrack (segment_id, soundtrack_id) VALUES (2, 1);

INSERT INTO character (name, note) VALUES ('Budi', 'anak tetangga');
INSERT INTO segment_character (segment_id, character_id) VALUES (3, 1);

INSERT INTO image (segment_id, file_path, caption)
VALUES (2, 'media/sd/sepeda.jpg', 'Foto contoh (berkas tidak disertakan)');