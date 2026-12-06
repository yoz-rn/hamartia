"use strict";

const SUPPORTED_VERSION = 1;

// Creating elements and appending a string results in plain text, not HTML. 
// This is intentional: the content of the story must not be inserted via `innerHTML`.
// Else, The result appears as plain text; no images are generated, and the script does not run.
function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (key === "className") node.className = value;
    else node.setAttribute(key, value);
  }
  for (const child of children) node.append(child);
  return node;
}

// This function locates the position of each excerpt within the content, sorts them, and then constructs paragraphs: 
// plain text, <mark> for evaluation snippets, and plain text again. 
// indexOf returns the first occurrence, which is the same as the behaviour of the `instr` function in the database trigger. 
// Overlapping snippets are skipped. The `cursor` variable marks the section of text that has already been written.

function renderContent(content, evaluations) {
  const ranges = [];
  for (const ev of evaluations) {
    const start = content.indexOf(ev.excerpt);
    if (start >= 0) ranges.push({ start, end: start + ev.excerpt.length, device: ev.device });
  }
  ranges.sort((a, b) => a.start - b.start);

  const p = el("p", { className: "content" });
  let cursor = 0;
  for (const r of ranges) {
    if (r.start < cursor) continue;
    if (r.start > cursor) p.append(content.slice(cursor, r.start));
    p.append(el("mark", { className: "evaluation", title: r.device }, content.slice(r.start, r.end)));
    cursor = r.end;
  }
  if (cursor < content.length) p.append(content.slice(cursor));
  return p;
}

// The ‘data-kind’ and ‘data-category’ attributes provide hooks for your CSS later on without altering the logic.
// Placeholder images are currently displayed only as captions and file paths, as the actual files do not yet exist.
function renderAnnotations(seg) {
  const items = [];
  for (const ev of seg.evaluations) items.push(["evaluation", `Evaluasi, ${ev.device}: ${ev.excerpt}`]);
  for (const st of seg.soundtracks) {
    const when = st.association === "during" ? "saat kejadian" : "terasosiasi belakangan";
    items.push(["soundtrack", `Lagu: ${st.title}, ${st.artist} (${when})`]);
  }
  for (const ch of seg.characters) {
    items.push(["character", `Tokoh: ${ch.name}${ch.note ? ` (${ch.note})` : ""}`]);
  }
  for (const im of seg.images) {
    items.push(["image", `Gambar: ${im.caption ?? "tanpa keterangan"} [${im.path}]`]);
  }
  if (items.length === 0) return null;

  const list = el("ul", { className: "annotations" });
  for (const [kind, text] of items) list.append(el("li", { "data-kind": kind }, text));
  return list;
}

function renderSegment(seg) {
  const label = seg.position === null ? seg.category : `${seg.category} (${seg.position})`;
  const node = el("article", { className: "segment", "data-category": seg.category },
    el("h4", { className: "category" }, label),
    renderContent(seg.content, seg.evaluations));
  const annotations = renderAnnotations(seg);
  if (annotations) node.append(annotations);
  return node;
}

// The display order follows the list of categories from the JSON, 
// with the `holds_subplots` logic being exactly the same as the `show` command in Python. Two different interfaces, one rule.

// The `format_version` is checked before rendering. 
// Other versions, or files that are not of default exports, result in a clear error message (probably).

function renderPlot(plot, categories) {
  const details = el("details", { className: "plot", open: "" }, el("summary", {}, plot.title));
  for (const cat of categories) {
    if (cat.holds_subplots) {
      for (const sub of plot.subplots) {
        const section = el("section", { className: "subplot" }, el("h3", {}, sub.title));
        for (const seg of sub.segments) {
          if (seg.category_id === cat.id) section.append(renderSegment(seg));
        }
        details.append(section);
      }
    } else {
      for (const seg of plot.segments) {
        if (seg.category_id === cat.id) details.append(renderSegment(seg));
      }
    }
  }
  return details;
}

function renderStory(data, container) {
  container.replaceChildren();
  if (data.format_version !== SUPPORTED_VERSION) {
    container.append(el("p", { className: "error" },
      `Format ekspor versi ${data.format_version} tidak didukung (diharapkan ${SUPPORTED_VERSION}).`));
    return;
  }
  if (data.arcs.length === 0) {
    container.append(el("p", {}, "Belum ada cerita pada ekspor ini."));
    return;
  }
  for (const arc of data.arcs) {
    const section = el("section", { className: "arc" }, el("h2", {}, arc.title));
    for (const plot of arc.plots) section.append(renderPlot(plot, data.categories));
    container.append(section);
  }
}

const story = document.getElementById("story");

async function loadDemo() {
  try {
    const response = await fetch("data/demo.json");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    renderStory(await response.json(), story);
  } catch (err) {
    story.replaceChildren(el("p", { className: "error" },
      `Gagal memuat data contoh: ${err.message}. Jalankan lewat server lokal, bukan membuka berkas langsung.`));
  }
}

document.getElementById("file-input").addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) return;
  try {
    renderStory(JSON.parse(await file.text()), story);
  } catch (err) {
    story.replaceChildren(el("p", { className: "error" }, `Berkas tidak dapat dibaca: ${err.message}`));
  }
});

loadDemo();