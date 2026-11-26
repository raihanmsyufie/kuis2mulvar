/* Engine panduan web Regi. Isi diambil dari window.KONTEN (konten.js). */
{
  const K = window.KONTEN;
  const $ = (s, el = document) => el.querySelector(s);
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const simpan = {
    get(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* tanpa storage */ } },
  };
  const KUNCI = "panduan-" + (K.kode || "x");
  let selesai = new Set(simpan.get(KUNCI + "-selesai", []));
  let sep = simpan.get(KUNCI + "-sep", ",");
  let modeRumus = false;

  // daftar langkah datar
  const LANGKAH = [];
  K.babak.forEach((b, bi) => b.langkah.forEach((l, li) => LANGKAH.push(Object.assign(l, { babak: b, no: b.nomor ? b.nomor + "." + (li + 1) : "" }))));
  const cari = (id) => LANGKAH.find((l) => l.id === id) || LANGKAH[0];

  // format angka gaya Indonesia
  const angka = (x, d = 3) => (x < 0 ? "−" : "") + Math.abs(x).toFixed(d).replace(".", ",");
  const persen = (x, d = 3) => angka(x * 100, d) + "%";
  window.FMT = { angka, persen };

  // ---------- render blok ----------
  function fmtRumus(f) { return sep === ";" ? f.replace(/,/g, ";") : f; }

  function blokSheet(b) {
    const id = "s" + Math.random().toString(36).slice(2, 8);
    const kol = b.kol;
    let h = `<div class="buku" id="${id}">`;
    if (b.judul) h += `<div class="lbl" style="margin:10px 0 0">${b.judul}</div>`;
    h += `<div class="bar-f"><div class="nm">&nbsp;</div><div class="fx">fx</div><div class="rm"></div></div><div class="ket-sel"></div>`;
    h += `<div class="grid"><table><thead><tr><th class="rn"></th>${kol.map((c) => `<th>${c}</th>`).join("")}</tr></thead><tbody>`;
    b.baris.forEach((r) => {
      if (r === "gap" || r[0] === "gap") {
        h += `<tr class="celah"><th class="rn">⋮</th>${kol.map(() => `<td>⋮</td>`).join("")}</tr>`;
        return;
      }
      h += `<tr><th class="rn">${r[0]}</th>`;
      kol.forEach((c, i) => {
        let s = r[i + 1];
        if (s === undefined || s === null || s === "") { h += "<td></td>"; return; }
        if (typeof s !== "object") s = { v: s };
        const teks = typeof s.v === "string" && !/^[−\-]?[\d.,]+%?$/.test(s.v);
        const kls = [s.f ? "f" : "", s.b ? "b" : "", s.hl ? "hl" : "", s.d ? "tarik" : "", teks || s.tx ? "tx" : ""].join(" ");
        const isi = s.v === undefined ? "" : s.v;
        h += `<td class="${kls}" data-a="${c}${r[0]}" ${s.f ? `data-f="${esc(s.f)}"` : ""} ${s.k ? `data-k="${esc(s.k)}"` : ""} data-v="${esc(isi)}">${esc(modeRumus && s.f ? fmtRumus(s.f) : isi)}</td>`;
      });
      h += "</tr>";
    });
    h += "</tbody></table></div>";
    if (b.tabs) h += `<div class="tab-sheet">${b.tabs.map((t) => `<span class="${t === b.aktif ? "aktif" : ""}">${esc(t)}</span>`).join("")}</div>`;
    if (b.cat) h += `<div class="cat">${b.cat}</div>`;
    return h + "</div>";
  }

  function blokDialog(b) {
    let n = 0;
    const alasan = [];
    let h = `<div class="dialog"><div class="jd"><span>${esc(b.judul)}</span><span>?  ✕</span></div>`;
    if (b.path) h += `<div class="path">Dibuka lewat <code>${esc(b.path)}</code></div>`;
    h += `<div class="bd">`;
    b.baris.forEach((r) => {
      if (r.seksi) { h += `<div class="seksi">${esc(r.seksi)}</div>`; return; }
      let nm = "";
      if (r.a) { n++; nm = `<span class="nmr">${n}</span>`; alasan.push(r.a); }
      let isi;
      if (r.cek !== undefined) isi = `<span class="cek"><i class="${r.cek ? "on" : ""}">${r.cek ? "✓" : ""}</i>${esc(r.l)}</span>`;
      else if (r.radio) isi = `<span class="cek">${r.radio.map((o) => `<i class="radio ${o === r.v ? "on" : ""}">${o === r.v ? "•" : ""}</i>${esc(o)}`).join("&nbsp;&nbsp;")}</span>`;
      else if (r.daftar) isi = `<div class="daftar">${r.daftar.map((x) => `<div>${esc(fmtRumus(x))}</div>`).join("")}</div>`;
      else isi = `<div class="kotak">${esc(r.v)}</div>`;
      const label = r.cek !== undefined ? "" : esc(r.l);
      h += `<div class="br">${nm || "<span></span>"}<span>${label}</span>${isi}</div>`;
    });
    h += `</div><div class="tombol">${(b.tombol || ["OK", "Cancel"]).map((t, i) => `<span class="${i === 0 ? "utama" : ""}">${esc(t)}</span>`).join("")}</div></div>`;
    if (alasan.length) h += `<ol class="alasan">${alasan.map((a, i) => `<li><span class="nmr" style="width:22px;height:22px;border-radius:50%;background:var(--hl);display:grid;place-items:center;font:600 12.5px Golos Text">${i + 1}</span><span>${a}</span></li>`).join("")}</ol>`;
    return h;
  }

  function blokTabel(b) {
    const kiri = new Set(b.kiri || []);
    let h = b.judul ? `<div class="lbl">${b.judul}</div>` : "";
    h += `<div class="gulir"><table class="t"><thead><tr>${b.head.map((x) => `<th>${x}</th>`).join("")}</tr></thead><tbody>`;
    b.rows.forEach((r, i) => {
      h += `<tr class="${(b.sorot || []).includes(i) ? "sorot" : ""}">${r.map((c, j) => `<td class="${kiri.has(j) ? "kiri" : ""}">${c}</td>`).join("")}</tr>`;
    });
    return h + "</tbody></table></div>";
  }

  function blokUji(b) {
    let h = `<div class="kartu">${b.judul ? `<div class="jdl">${b.judul}</div>` : ""}<div class="uji-grid">`;
    b.baris.forEach(([k, v]) => { h += `<div class="k">${k}</div><div class="v">${v}</div>`; });
    return h + "</div></div>";
  }

  function blokLatihan(b) {
    let h = `<div class="kartu"><div class="jdl">${b.judul || "Coba dulu"}</div>`;
    b.soal.forEach((s, i) => {
      h += `<div class="soal" data-k="${s.k}" data-tol="${s.tol || 0.001}" data-jw="${esc(s.jw || "")}"><div class="j">${i + 1}. ${s.q}</div>
        <div class="baris"><input inputmode="decimal" aria-label="Jawaban soal ${i + 1}" placeholder="jawaban${s.unit ? " (" + s.unit + ")" : ""}"><button class="tbl alt" data-cek>Cek</button></div><div class="hasil-cek" aria-live="polite"></div></div>`;
    });
    return h + "</div>";
  }

  function blokRumus(b) {
    let h = `<div class="kartu">${b.judul ? `<div class="jdl">${b.judul}</div>` : ""}<div class="rumus">\\[${b.tex}\\]</div>`;
    if (b.ket) h += `<div class="lbl" style="margin-top:6px">Keterangan</div><ul class="ket">${b.ket.map(([s, a]) => `<li>\\(${s}\\) = ${a}</li>`).join("")}</ul>`;
    return h + "</div>";
  }

  const RENDER = {
    teks: (b) => b.html,
    kartu: (b) => `<div class="kartu ${b.kelas || ""}">${b.judul ? `<div class="jdl">${b.judul}</div>` : ""}${b.html}</div>`,
    sheet: blokSheet,
    dialog: blokDialog,
    tabel: blokTabel,
    uji: blokUji,
    latihan: blokLatihan,
    rumus: blokRumus,
    alur: (b) => `<div class="alur">${b.item.map((x) => `<div><b>${x.b}</b>${x.isi}${x.small ? `<small>${x.small}</small>` : ""}</div>`).join("")}</div>`,
    grafik: (b) => `<div class="kartu"><div class="jdl">${b.judul}</div><div class="legenda" data-leg="${b.jenis}"></div><div class="fig" data-grafik="${b.jenis}"><svg></svg></div>${b.cat ? `<div class="j" style="margin-top:10px">${b.cat}</div>` : ""}</div>`,
    slider: (b) => `<div class="kartu" data-slider="${b.set}"><div class="jdl">${b.judul}</div><div class="slider-b"></div><div class="kpi"></div><div class="fig" style="height:320px" data-grafik="slider${b.set}"><svg></svg></div></div>`,
  };

  // ---------- grafik ----------
  const W = (svg) => [svg.clientWidth || svg.parentNode.clientWidth, svg.clientHeight || svg.parentNode.clientHeight];
  function plot(svg, cfg) {
    const [w, hh] = W(svg);
    const m = { l: 64, r: 22, t: 14, b: 48 };
    const sx = (x) => m.l + ((x - cfg.x[0]) / (cfg.x[1] - cfg.x[0])) * (w - m.l - m.r);
    const sy = (y) => hh - m.b - ((y - cfg.y[0]) / (cfg.y[1] - cfg.y[0])) * (hh - m.t - m.b);
    let s = "";
    const nt = w < 520 ? 4 : 6;
    for (let i = 0; i <= nt; i++) {
      const yv = cfg.y[0] + (i * (cfg.y[1] - cfg.y[0])) / nt;
      s += `<line x1="${m.l}" x2="${w - m.r}" y1="${sy(yv)}" y2="${sy(yv)}" stroke="var(--sf2)"/><text x="${m.l - 8}" y="${sy(yv) + 4}" text-anchor="end">${cfg.fy(yv)}</text>`;
      const xv = cfg.x[0] + (i * (cfg.x[1] - cfg.x[0])) / nt;
      s += `<text x="${sx(xv)}" y="${hh - m.b + 18}" text-anchor="middle">${cfg.fx(xv)}</text>`;
    }
    s += `<text x="${(m.l + w - m.r) / 2}" y="${hh - 8}" text-anchor="middle">${cfg.xl}</text>`;
    s += `<text transform="translate(14 ${(m.t + hh - m.b) / 2}) rotate(-90)" text-anchor="middle">${cfg.yl}</text>`;
    cfg.layer.forEach((L) => {
      if (L.type === "line") {
        s += `<polyline fill="none" stroke="${L.color}" stroke-width="${L.width || 2}" ${L.dash ? `stroke-dasharray="${L.dash}"` : ""} points="${L.pts.map((p) => sx(p[0]) + "," + sy(p[1])).join(" ")}"/>`;
      }
      if (L.type === "pts") {
        L.pts.forEach((p) => {
          s += `<circle cx="${sx(p[0])}" cy="${sy(p[1])}" r="${L.r || 4.5}" fill="${L.color}" stroke="var(--sf)" stroke-width="1.5"/>`;
          if (p[2]) s += `<text class="lbl-t" x="${sx(p[0]) + (p[3] || 8)}" y="${sy(p[1]) + (p[4] || -7)}" text-anchor="${(p[3] || 8) < 0 ? "end" : "start"}">${p[2]}</text>`;
        });
      }
    });
    svg.innerHTML = s;
  }
  const P = (v) => persen(v, 1);
  const D = K.data;
  const GRAFIK = {
    sml() {
      const c = D.capm, pts = D.saham.map((s) => [c.saham[s].beta, c.saham[s].er_hist, s]);
      return { x: [0, 2.1], y: [-0.01, 0.055], xl: "β (risiko sistematis)", yl: "E(R) per bulan", fx: (v) => angka(v, 1), fy: P,
        layer: [{ type: "line", color: "var(--k2)", pts: [[0, c.Rf], [2.1, c.Rf + 2.1 * c.premi]] },
          { type: "pts", color: "var(--k1)", pts },
          { type: "pts", color: "var(--k2)", r: 6, pts: [[0, c.Rf, "Rf", 8, -8], [1, c.ERm, "Pasar (IHSG)", 8, 16]] }],
        leg: [["var(--k1)", "Saham (E(R) historis)"], ["var(--k2)", "Garis SML, Rf, dan titik pasar"]] };
    },
    apt() {
      const a = D.apt.saham, pts = D.saham.map((s) => [a[s].er_apt, a[s].er_geo, s]);
      return { x: [0, 0.036], y: [0, 0.036], xl: "E(R) APT (return yang pantas)", yl: "E(R) geometrik", fx: P, fy: P,
        layer: [{ type: "line", color: "var(--k2)", pts: [[0, 0], [0.036, 0.036]] }, { type: "pts", color: "var(--k1)", pts }],
        leg: [["var(--k1)", "Saham"], ["var(--k2)", "Garis wajar Y = X"]] };
    },
    frontier() {
      const L = [];
      [["A", "var(--k1)"], ["B", "var(--k3)"]].forEach(([S, col]) => {
        const mw = D["mw" + S];
        const ef = mw.frontier.filter((r) => r.status === "efisien");
        const ti = mw.frontier.filter((r) => r.status !== "efisien");
        L.push({ type: "line", color: col, dash: "5 5", pts: ti.map((r) => [r.sp, r.erp]).concat([[mw.gmv.sp, mw.gmv.erp]]) });
        L.push({ type: "line", color: col, pts: [[mw.gmv.sp, mw.gmv.erp]].concat(ef.map((r) => [r.sp, r.erp])) });
        const best = mw.frontier.find((r) => r.no === mw.best.sharpe);
        L.push({ type: "pts", color: col, r: 6, pts: [[mw.gmv.sp, mw.gmv.erp, "GMV " + S, S === "A" ? -10 : 10, S === "A" ? -6 : 14], [best.sp, best.erp, "Sharpe maks " + S, 10, S === "A" ? -6 : 14]] });
      });
      const mA = D.mwA;
      L.push({ type: "pts", color: "var(--k4)", r: 4, pts: mA.kode.map((s, i) => [mA.sd[i], mA.mu[i], s, 8, s === "BBNI" ? 14 : -6]).concat([[D.bench.sp, D.bench.erp, "IHSG", 8, 14]]) });
      return { x: [0.03, 0.21], y: [0, 0.055], xl: "Risiko σp per bulan", yl: "E(Rp) per bulan", fx: P, fy: P, layer: L,
        leg: [["var(--k1)", "Set A (CAPM)"], ["var(--k3)", "Set B (APT)"], ["var(--k4)", "Saham tunggal dan IHSG"]] };
    },
  };
  function gambarSemua(root) {
    root.querySelectorAll("[data-grafik]").forEach((fig) => {
      const jenis = fig.dataset.grafik;
      const svg = fig.querySelector("svg");
      const draw = () => {
        if (jenis.startsWith("slider")) return gambarSlider(fig.closest("[data-slider]"));
        const cfg = GRAFIK[jenis]();
        plot(svg, cfg);
        const leg = fig.parentNode.querySelector("[data-leg]");
        if (leg) leg.innerHTML = cfg.leg.map(([c, t]) => `<span><i style="background:${c}"></i>${t}</span>`).join("");
      };
      const ro = new ResizeObserver(draw);
      ro.observe(fig);
    });
  }

  // slider bobot
  function pasangSlider(box) {
    const mw = D["mw" + box.dataset.slider];
    const n = mw.kode.length;
    box._w = mw.kode.map(() => 1 / n);
    box.querySelector(".slider-b").innerHTML = mw.kode.map((s, i) => `<label>${s} <span data-wv="${i}">${persen(1 / n, 1)}</span><input type="range" min="0" max="100" value="${100 / n}" data-i="${i}" aria-label="Bobot ${s}"></label>`).join("") +
      `<label>&nbsp;<button class="tbl alt" data-preset="gmv">Pakai bobot GMV</button></label><label>&nbsp;<button class="tbl alt" data-preset="eq">Kembali ke 1/N</button></label>`;
    box.addEventListener("input", (e) => {
      if (!e.target.dataset.i) return;
      const raw = [...box.querySelectorAll("input[type=range]")].map((x) => +x.value);
      const tot = raw.reduce((a, b) => a + b, 0) || 1;
      box._w = raw.map((x) => x / tot);
      gambarSlider(box);
    });
    box.addEventListener("click", (e) => {
      const p = e.target.dataset.preset;
      if (!p) return;
      box._w = p === "gmv" ? mw.gmv.w.slice() : mw.kode.map(() => 1 / n);
      box.querySelectorAll("input[type=range]").forEach((x, i) => { x.value = box._w[i] * 100; });
      gambarSlider(box);
    });
  }
  function gambarSlider(box) {
    const mw = D["mw" + box.dataset.slider], w = box._w;
    const erp = w.reduce((a, x, i) => a + x * mw.mu[i], 0);
    let v = 0;
    w.forEach((wi, i) => w.forEach((wj, j) => { v += wi * wj * mw.cov[i][j]; }));
    const sp = Math.sqrt(v), bp = w.reduce((a, x, i) => a + x * mw.beta[i], 0);
    const rf = D.capm.Rf;
    box.querySelectorAll("[data-wv]").forEach((s, i) => { s.textContent = persen(w[i], 1); });
    box.querySelector(".kpi").innerHTML = [["E(Rp)", persen(erp)], ["σp", persen(sp)], ["βp", angka(bp)], ["Sharpe", angka((erp - rf) / sp)]].map(([a, b]) => `<div><b>${b}</b><span>${a}</span></div>`).join("");
    const ef = mw.frontier;
    plot(box.querySelector("svg"), { x: [0.03, 0.21], y: [0, 0.055], xl: "σp per bulan", yl: "E(Rp)", fx: P, fy: P,
      layer: [{ type: "line", color: "var(--konteks)", pts: [[mw.gmv.sp, mw.gmv.erp]].concat(ef.filter((r) => r.status === "efisien").map((r) => [r.sp, r.erp])) },
        { type: "line", color: "var(--konteks)", dash: "5 5", pts: ef.filter((r) => r.status !== "efisien").map((r) => [r.sp, r.erp]).concat([[mw.gmv.sp, mw.gmv.erp]]) },
        { type: "pts", color: "var(--k2)", r: 7, pts: [[sp, erp, "Portofolio lu", 10, -8]] }] });
  }

  // ---------- halaman ----------
  function renderNav(aktif) {
    const total = LANGKAH.filter((l) => l.no).length;
    const sdh = LANGKAH.filter((l) => l.no && selesai.has(l.id)).length;
    let h = `<div class="kemajuan">${sdh} dari ${total} langkah selesai<div class="batang"><i style="width:${(100 * sdh) / total}%"></i></div></div>`;
    K.babak.forEach((b) => {
      h += `<div class="nav-babak"><a href="#${b.langkah[0].id}">${b.judul}</a><ol>`;
      b.langkah.forEach((l) => {
        h += `<li><a href="#${l.id}" class="${l.id === aktif ? "aktif" : ""} ${selesai.has(l.id) ? "selesai" : ""}"><span class="no">${l.no}</span><span>${l.judul}</span></a></li>`;
      });
      h += "</ol></div>";
    });
    $("#samping").innerHTML = h;
  }

  function render() {
    const id = (location.hash || "#peta").slice(1);
    const L = cari(id);
    const i = LANGKAH.indexOf(L);
    const prev = LANGKAH[i - 1], next = LANGKAH[i + 1];
    let h = `<div class="kepala"><h1>${L.judul}</h1>${L.meta ? `<div class="meta">${L.meta}</div>` : ""}</div>`;
    if (L.kenapa) h += `<div class="kenapa j">${L.kenapa}</div>`;
    (L.blok || []).forEach((b) => { h += RENDER[b.t](b); });
    h += `<div class="bawah">${prev ? `<a class="tbl alt" href="#${prev.id}">Sebelumnya</a>` : "<span></span>"}
      <div class="tengah">${L.no ? `<button class="tbl ${selesai.has(L.id) ? "alt" : ""}" data-selesai>${selesai.has(L.id) ? "Sudah ditandai selesai" : "Tandai selesai lalu lanjut"}</button>` : ""}</div>
      ${next ? `<a class="tbl" href="#${next.id}">Lanjut: ${next.no || ""} ${next.judul}</a>` : "<span></span>"}</div>`;
    const isi = $("#isi");
    // koma desimal di dalam LaTeX ditulis {,} supaya tidak dibaca pemisah
    if (sep === ";") h = h.replace(/<code>(=[^<]*)<\/code>/g, (m, f) => "<code>" + f.replace(/,/g, ";") + "</code>");
    h = h.replace(/\\\(([\s\S]*?)\\\)|\\\[([\s\S]*?)\\\]/g, (m) => m.replace(/(\d),(\d)/g, "$1{,}$2"));
    isi.innerHTML = h;
    renderNav(L.id);
    document.body.classList.remove("menu-buka");
    isi.querySelectorAll("[data-slider]").forEach(pasangSlider);
    gambarSemua(isi);
    requestAnimationFrame(() => setTimeout(() => isi.querySelectorAll(".mark").forEach((m) => m.classList.add("on")), 120));
    const ketik = () => window.MathJax && MathJax.typesetPromise ? MathJax.typesetPromise([isi]).catch(() => {}) : setTimeout(ketik, 200);
    ketik();
    window.scrollTo(0, 0);
    document.title = (L.no ? L.no + " " : "") + L.judul + " · Kuis 2 MIP";
  }

  // ---------- event ----------
  document.addEventListener("click", (e) => {
    const td = e.target.closest("td.f, td[data-k]");
    if (td) {
      const buku = td.closest(".buku");
      buku.querySelectorAll("td.pilih").forEach((x) => x.classList.remove("pilih"));
      td.classList.add("pilih");
      $(".nm", buku).textContent = td.dataset.a;
      $(".rm", buku).textContent = td.dataset.f ? fmtRumus(td.dataset.f) : td.dataset.v;
      $(".ket-sel", buku).innerHTML = td.dataset.k || (td.dataset.f ? "Hasilnya " + td.dataset.v : "");
      return;
    }
    if (e.target.closest("[data-cek]")) {
      const box = e.target.closest(".soal");
      const raw = box.querySelector("input").value.replace("%", "").replace(/\s/g, "").replace("−", "-").replace(",", ".");
      const x = parseFloat(raw), k = parseFloat(box.dataset.k), tol = parseFloat(box.dataset.tol);
      const out = box.querySelector(".hasil-cek");
      if (isNaN(x)) { out.textContent = "Isi angkanya dulu."; return; }
      const ok = Math.abs(x - k) <= tol;
      out.innerHTML = (ok ? `<span class="naik">Benar.</span> ` : `<span class="turun">Belum pas.</span> `) + box.dataset.jw;
      return;
    }
    if (e.target.closest("[data-selesai]")) {
      const id = (location.hash || "#peta").slice(1);
      const L = cari(id);
      if (selesai.has(L.id)) selesai.delete(L.id); else selesai.add(L.id);
      simpan.set(KUNCI + "-selesai", [...selesai]);
      const i = LANGKAH.indexOf(L);
      if (selesai.has(L.id) && LANGKAH[i + 1]) location.hash = LANGKAH[i + 1].id; else render();
      return;
    }
    if (e.target.closest("#tbl-menu")) document.body.classList.toggle("menu-buka");
  });
  $("#sk-rumus").addEventListener("change", (e) => { modeRumus = e.target.checked; render(); });
  document.querySelectorAll(".sk-pisah button").forEach((b) => {
    b.classList.toggle("aktif", b.dataset.sep === sep);
    b.addEventListener("click", () => {
      sep = b.dataset.sep; simpan.set(KUNCI + "-sep", sep);
      document.querySelectorAll(".sk-pisah button").forEach((x) => x.classList.toggle("aktif", x === b));
      render();
    });
  });
  window.addEventListener("hashchange", render);
  render();
}
