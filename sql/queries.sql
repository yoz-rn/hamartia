-- Tampilkan seluruh cerita berurutan
SELECT arc, plot, subplot, category, position, content
FROM v_segment_full
ORDER BY arc_pos, plot_pos, segment_id;

-- Plot mana yang belum punya subplot?
SELECT plot.title AS plot
FROM plot
LEFT JOIN subplot ON subplot.plot_id = plot.id
WHERE subplot.id IS NULL;

-- Apakah ada kategori ganda dalam satu plot?
SELECT plot_id, category_id, COUNT(*) AS jumlah
FROM segment
WHERE plot_id IS NOT NULL
GROUP BY plot_id, category_id
HAVING COUNT(*) > 1;

-- Di kategori Labov mana evaluasi saya muncul?
SELECT labov_category.name    AS kategori,
       evaluation_device.name AS perangkat,
       evaluation.excerpt
FROM evaluation
JOIN evaluation_device ON evaluation_device.id = evaluation.device_id
JOIN segment           ON segment.id           = evaluation.segment_id
JOIN labov_category    ON labov_category.id    = segment.category_id
ORDER BY segment.id;

-- Lagu apa menemani bagian cerita mana?
SELECT v.arc, v.plot, v.category,
       soundtrack.title AS lagu,
       artist.name      AS artis,
       segment_soundtrack.association
FROM segment_soundtrack
JOIN v_segment_full v ON v.segment_id = segment_soundtrack.segment_id
JOIN soundtrack       ON soundtrack.id = segment_soundtrack.soundtrack_id
JOIN artist           ON artist.id     = soundtrack.artist_id
ORDER BY v.arc_pos, v.plot_pos, v.segment_id;

-- Siapa saja tokoh di tiap segmen?
SELECT v.plot, v.category,
       GROUP_CONCAT(character.name, ', ') AS tokoh
FROM segment_character
JOIN v_segment_full v ON v.segment_id = segment_character.segment_id
JOIN character       ON character.id  = segment_character.character_id
GROUP BY v.segment_id
ORDER BY v.arc_pos, v.plot_pos, v.segment_id;

-- Apakah query ini memakai index?
EXPLAIN QUERY PLAN
SELECT * FROM segment WHERE category_id = 3;

-- Adakah baris orphan?
PRAGMA foreign_key_check;

-- Evaluasi yang excerpt-nya tidak lagi ada di content segmen
SELECT evaluation.id, evaluation.segment_id, evaluation.excerpt
FROM evaluation
JOIN segment ON segment.id = evaluation.segment_id
WHERE instr(segment.content, evaluation.excerpt) = 0;

-- i always forgor
UPDATE segment
SET email = 'new@example.com'
WHERE id = 42;