"""Bangun web/konten.js dari hasil.json. Semua angka diambil dari hasil hitung, bukan diketik."""
import json
import numpy as np

d = json.load(open("hasil.json"))
S = d["saham"]                       # BBRI BMRI BBNI ASII UNTR BRMS
C = d["capm"]; A = d["apt"]; MA = d["mwA"]; MB = d["mwB"]; BE = d["bench"]
cs = C["saham"]; r1 = A["reg1"]; r2 = A["reg2"]; aps = A["saham"]
KOL6 = "CDEFGH"


# ---------- format ----------
def n(x, k=3):           # angka gaya Indonesia
    return ("−" if x < 0 else "") + f"{abs(x):.{k}f}".replace(".", ",")


def p(x, k=3):           # persen gaya Indonesia
    return n(x * 100, k) + "%"


def xn(x, k=3):          # tampilan Excel laptop Regi (desimal titik)
    return ("-" if x < 0 else "") + f"{abs(x):.{k}f}"


def xp(x, k=3):
    return xn(x * 100, k) + "%"


def mk(t):
    return f'<span class="mark">{t}</span>'


def cell(v, f=None, k=None, **kw):
    c = {"v": v}
    if f: c["f"] = f
    if k: c["k"] = k
    c.update(kw)
    return c


def T(*blok): return list(blok)


def teks(h): return {"t": "teks", "html": h}


def kartu(judul, h, kelas=""): return {"t": "kartu", "judul": judul, "html": h, "kelas": kelas}


def catat(h): return kartu("Yang dicatat di lembar jawaban", h, "catat")


def jebak(*li): return kartu("Jebakan", "<ul>" + "".join(f"<li>{x}</li>" for x in li) + "</ul>", "jebak")


def tabel(head, rows, judul=None, sorot=None, kiri=None):
    b = {"t": "tabel", "head": head, "rows": rows}
    if judul: b["judul"] = judul
    if sorot: b["sorot"] = sorot
    if kiri: b["kiri"] = kiri
    return b


def rumus(tex, ket=None, judul=None):
    b = {"t": "rumus", "tex": tex}
    if ket: b["ket"] = ket
    if judul: b["judul"] = judul
    return b


def latihan(*soal): return {"t": "latihan", "soal": list(soal)}


def q(soal, kunci, jw, tol=0.002, unit="%"): return {"q": soal, "k": kunci, "tol": tol, "unit": unit, "jw": jw}


TABS = ["Data", "Return", "CAPM", "Reg CAPM", "Reg1", "APT", "Input A", "Frontier A", "Input B", "Frontier B", "Evaluasi"]


def sheet(aktif, kol, baris, cat=None, judul=None):
    b = {"t": "sheet", "tabs": TABS, "aktif": aktif, "kol": list(kol), "baris": baris}
    if cat: b["cat"] = cat
    if judul: b["judul"] = judul
    return b


bulan = d["bulan"]; H = d["harga"]; R = d["ret"]; F = d["faktor"]

# =====================================================================
# PETA
# =====================================================================
peta = [{
    "id": "peta", "judul": "Kuis 2 MIP dari harga mentah sampai rapor portofolio",
    "meta": "CAPM, APT, Markowitz, dan evaluasi kinerja · contoh berjalan data Kelompok 4, 6 saham MSCI Indonesia, Okt 2021 sampai Sep 2026",
    "kenapa": f"""<p>Kelompok 4 berperan sebagai manajer investasi kecil yang memegang enam saham hasil penyaringan Project ETS. Pertanyaan besarnya
    {mk('<b>saham mana yang layak dibeli, dengan porsi berapa, dan seberapa bagus hasilnya?</b>')} Empat materi Kuis 2 menjawab pertanyaan itu secara berurutan,
    dan tiap babak memakai hasil babak sebelumnya. Jadi kalau satu angka di CAPM salah, Markowitz dan evaluasi ikut salah.</p>""",
    "blok": T(
        {"t": "alur", "item": [
            {"b": "1. CAPM", "isi": "Harga pasaran. Return yang pantas ditentukan satu ukuran, yaitu seberapa ikut arus pasar (β).", "small": "Membawa β, Rf, E(Rm), status → Set A"},
            {"b": "2. APT", "isi": "Pendapat kedua dari tiga patokan makro, yaitu kurs, emas, dan kejutan inflasi.", "small": "Membawa α APT, status → Set B"},
            {"b": "3. Markowitz", "isi": "Meracik keranjang. Saham yang geraknya tidak kompak membuat keranjang lebih tenang.", "small": "Membawa bobot, E(Rp), σp per portofolio"},
            {"b": "4. Evaluasi", "isi": "Rapor dari tiga guru, yaitu Sharpe, Treynor, dan Jensen, dibanding IHSG.", "small": "Menghasilkan rekomendasi portofolio"},
        ]},
        tabel(["Babak", "Pertanyaan", "Angka yang dibawa ke babak berikutnya"], [
            ["CAPM", "Saham mana yang return historisnya di atas return yang pantas?", "β tiap saham, Rf, E(Rm), premi, status (Set A)"],
            ["APT", "Kalau diukur pakai faktor makro, statusnya masih sama?", "α APT dan status (Set B)"],
            ["Markowitz", "Porsi tiap saham berapa supaya risikonya paling kecil untuk return tertentu?", "Tabel frontier, GMV, bobot"],
            ["Evaluasi", "Portofolio mana yang paling bagus, dan apakah mengalahkan IHSG?", "Rekomendasi"],
        ], judul="Peta baca", kiri=[1, 2]),
        kartu("Cara pakai halaman ini", """<ul>
          <li>Tiap langkah punya tiruan sheet. Sel bertanda titik biru bisa diklik untuk melihat rumus dan logikanya di bar rumus.</li>
          <li>Saklar <b>Tampilkan rumus</b> di atas berfungsi seperti Ctrl+` di Excel, semua sel menampilkan rumusnya.</li>
          <li>Saklar <b>Koma / Titik koma</b> mengganti pemisah argumen. Excel dengan desimal titik pakai koma, Excel pengaturan Indonesia pakai titik koma.</li>
          <li>Angka di dalam sheet ditulis seperti tampilan Excel (desimal titik). Angka di teks ditulis gaya Indonesia (desimal koma).</li>
          <li>Tombol Tandai selesai menyimpan progres di browser ini. Langkah <a href="#kilat">Jalur kilat kuis</a> di paling bawah berisi urutan minimal buat dikerjakan di SEB.</li></ul>"""),
        tabel(["Sheet", "Isi", "Dipakai di"], [
            ["Data", "Harga akhir bulan 6 saham, IHSG, BI-Rate, kurs, emas, inflasi", "Semua"],
            ["Return", "Return saham dan IHSG, Rf bulanan, F1 sampai F3, rekap rata-rata", "Semua"],
            ["CAPM, Reg CAPM", "Parameter pasar, β, uji t, α, status", "Babak 1, 3, 4"],
            ["Reg1, APT", "Regresi pertama, regresi kedua, valuasi APT", "Babak 2, 3"],
            ["Input A, Frontier A", "Kovarians, model portofolio, Solver, 25 titik Set A", "Babak 3, 4"],
            ["Input B, Frontier B", "Sama untuk Set B", "Babak 3, 4"],
            ["Evaluasi", "Tabel banding Set A, Set B, IHSG", "Babak 4"],
        ], judul="Rencana buku kerja yang dibangun dari awal", kiri=[1]),
    )
}]

# =====================================================================
# BABAK 1 CAPM
# =====================================================================
row_data = lambda i: [i + 3, bulan[i]] + [xn(H[s][i], 2) for s in S] + [xn(H["IHSG"][i], 2), xn(H["BIRATE"][i], 2), xn(H["KURS"][i], 0), xn(H["EMAS"][i], 1), xn(H["INFLASI"][i], 2)]
data_rows = [[2, cell("Bulan", b=1)] + [cell(s, b=1) for s in S] + [cell("IHSG", b=1), cell("BI-Rate (%)", b=1), cell("Kurs", b=1), cell("Emas", b=1), cell("Inflasi (%)", b=1)]]
data_rows += [row_data(i) for i in (0, 1, 2)] + ["gap", row_data(60)]


def ret_row(i, rumus=True):
    rr = i + 4  # baris Excel
    out = [rr, bulan[i + 1]]
    for j, s in enumerate(S + ["IHSG"]):
        c = "CDEFGHI"[j]
        out.append(cell(xp(R[s][i]), f"=(Data!{c}{rr}-Data!{c}{rr-1})/Data!{c}{rr-1}" if rumus else None,
                        "Return bulan ini = (harga bulan ini − harga bulan lalu) / harga bulan lalu. Baris Data dan Return sejajar, jadi rujukannya baris yang sama dan baris tepat di atasnya." if (rumus and j == 0) else None))
    out.append(cell(xp(d["rf_bln"][i]), f"=Data!J{rr}/100/12", "BI-Rate dalam % per tahun. Dibagi 100 jadi desimal, dibagi 12 jadi per bulan (Panduan CAPM bagian 3)." if i == 0 else None))
    out.append(cell(xp(F["F1 kurs"][i]), f"=(Data!K{rr}-Data!K{rr-1})/Data!K{rr-1}", "Kurs berbentuk harga, jadi faktornya return. Positif artinya rupiah melemah." if i == 0 else None))
    out.append(cell(xp(F["F2 emas"][i]), f"=(Data!L{rr}-Data!L{rr-1})/Data!L{rr-1}"))
    out.append(cell(xn(F["F3 inflasi"][i], 4), f"=(Data!M{rr}-Data!M{rr-1})/100", "Inflasi bukan harga, jadi faktornya kejutan, yaitu inflasi bulan ini dikurangi bulan lalu, dibagi 100 karena datanya dalam persen." if i == 0 else None))
    return out


am = {s: float(np.mean(R[s])) for s in S + ["IHSG"]}
ret_rows = [[2, cell("Return bulanan (desimal, format persen)", b=1)],
            [3, cell("Bulan", b=1)] + [cell(s, b=1) for s in S] + [cell("IHSG", b=1), cell("Rf", b=1), cell("F1 kurs", b=1), cell("F2 emas", b=1), cell("F3 inflasi", b=1)]]
ret_rows += [ret_row(0), ret_row(1), "gap", ret_row(59)]
ret_rows += [[65, cell("Rata-rata (AM)", b=1)] + [cell(xp(am[s]), f"=AVERAGE({c}4:{c}63)", "Rata-rata aritmatik, dipakai CAPM dan Markowitz. Tulis di C65 lalu tarik ke kanan sampai M65." if s == "BBRI" else None, d=1) for s, c in zip(S + ["IHSG"], "CDEFGHI")]
             + [cell(xp(C["Rf"]), "=AVERAGE(J4:J63)", "Rf rata-rata per bulan, dipakai di CAPM sebagai Rf.", hl=1)],
             [66, cell("Rata-rata geometrik", b=1)] + [cell(xp(A["geo"][s]), f"=GEOMEAN(1+{c}4:{c}63)-1", "Rata-rata geometrik, khusus APT (Panduan APT 5.1). Di Excel lama tekan Ctrl+Shift+Enter, atau pakai =EXP(SUMPRODUCT(LN(1+C4:C63))/COUNT(C4:C63))-1." if s == "BBRI" else None, d=1) for s, c in zip(S, "CDEFGH")],
             [67, cell("Simpangan baku populasi", b=1)] + [cell(xp(float(np.std(R[s]))), f"=STDEV.P({c}4:{c}63)", "STDEV.P (pembagi n), sejalan dengan kovarians populasi Markowitz. Kolom IHSG dipakai sebagai σm di evaluasi." if s == "BBRI" else None, d=1) for s, c in zip(S + ["IHSG"], "CDEFGHI")]]

capm_param = [[2, cell("Parameter", b=1), cell("Nilai", b=1)],
              [3, "Rf rata-rata per bulan", cell(xp(C["Rf"]), "=Return!J65", "Ditangkap sekali dari sheet Return. Semua rumus di sheet ini cukup merujuk $C$3.", hl=1)],
              [4, "E(Rm) rata-rata IHSG", cell(xp(C["ERm"]), "=Return!I65", "Rata-rata aritmatik return IHSG (Panduan CAPM langkah 2).", hl=1)],
              [5, "Premi risiko pasar", cell(xp(C["premi"]), "=C4-C3", "E(Rm) − Rf. Negatif di data ini, artinya rata-rata IHSG kalah dari bunga BI.", hl=1)],
              [6, "α uji", 0.05],
              [7, "df", cell(str(C["df"]), "=COUNT(Return!I4:I63)-2", "n − 2 karena regresi punya dua parameter, intersep dan β.")],
              [8, "t tabel", cell(xn(C["t_tab"]), "=T.INV.2T(C6,C7)", "Nilai kritis uji dua arah, α 5%, df 58.")]]


def capm_row(r, label, key, frm, ket=None, fmt=xp, hl=False):
    out = [r, cell(label, b=1)]
    for j, s in enumerate(S):
        c = KOL6[j]
        v = cs[s][key] if isinstance(key, str) else key(s)
        out.append(cell(fmt(v) if not isinstance(v, str) else v, frm(c), ket if j == 0 else None, d=1, hl=hl))
    return out


capm_tab = [[10, cell("Ukuran", b=1)] + [cell(s, b=1) for s in S],
            capm_row(11, "β", "beta", lambda c: f"=SLOPE(Return!{c}4:{c}63,Return!$I$4:$I$63)", "SLOPE(y, x). Return saham ditulis lebih dulu, baru IHSG. Kolom IHSG dikunci dengan $ supaya saat ditarik ke kanan yang bergeser hanya kolom saham.", lambda v: xn(v)),
            capm_row(12, "R²", "r2", lambda c: f"=RSQ(Return!{c}4:{c}63,Return!$I$4:$I$63)", "Seberapa besar gerak saham dijelaskan IHSG.", lambda v: xn(v)),
            capm_row(13, "E(R) historis", "er_hist", lambda c: f"=Return!{c}65", "Ambil rata-rata aritmatik dari baris 65 sheet Return."),
            capm_row(14, "E(R) CAPM", "er_capm", lambda c: f"=$C$3+{c}11*$C$5", "Rf + β × premi. Rf dan premi dikunci karena satu nilai untuk semua saham."),
            capm_row(15, "α", "alpha", lambda c: f"={c}13-{c}14", "E(R) historis − E(R) CAPM.", hl=True),
            capm_row(16, "Status", "status", lambda c: f'=IF({c}15>0,"Undervalued","Overvalued")', "α positif berarti titik saham di atas SML."),
            capm_row(17, "se β", "se_beta", lambda c: f"=INDEX(LINEST(Return!{c}4:{c}63,Return!$I$4:$I$63,TRUE,TRUE),2,1)", "LINEST baris 2 kolom 1 = standard error β. Bisa juga diambil dari output Regression kolom Standard Error.", lambda v: xn(v)),
            capm_row(18, "t hitung", "t_beta", lambda c: f"={c}11/{c}17", "t = β / se(β).", lambda v: xn(v)),
            capm_row(19, "p-value", "p_beta", lambda c: f"=T.DIST.2T(ABS({c}18),$C$7)", "Peluang dua arah. Kalau di bawah 0,05, β signifikan.", lambda v: xn(v, 4)),
            capm_row(20, "Keputusan uji β", lambda s: "Tolak H0" if abs(cs[s]["t_beta"]) > C["t_tab"] else "Gagal tolak H0", lambda c: f'=IF(ABS({c}18)>$C$8,"Tolak H0","Gagal tolak H0")', "Bandingkan |t hitung| dengan t tabel di $C$8.")]

bm = cs["BMRI"]
babak1 = [
    {"id": "capm-1", "judul": "Susun sheet Data",
     "meta": "Bahan semua babak ada di sini, jadi susunannya menentukan rumus di sheet lain",
     "kenapa": f"""<p>Semua analisis Kuis 2 memakai data bulanan dengan tanggal yang sama. Sheet Data berisi harga akhir bulan enam saham, IHSG sebagai
     {mk('proxy pasar')}, BI-Rate sebagai proxy Rf, lalu kurs, emas, dan inflasi untuk APT. Data dimulai {mk('satu bulan sebelum return pertama')} (Sep 2021),
     karena return dan kejutan butuh nilai bulan sebelumnya. Jadi 61 baris harga menghasilkan 60 return.</p>""",
     "blok": T(
         sheet("Data", "BCDEFGHIJKLM", data_rows, cat="Header di baris 2, data mulai B3. Pola mulai di B2 ini dipakai di semua sheet supaya alamat sel gampang diingat."),
         tabel(["Kolom", "Isi", "Kenapa"], [
             ["C sampai H", "Harga 6 saham", "Saham lolos penyaringan Project ETS, urutan sama dengan CAPM kelompok"],
             ["I", "IHSG", "Indeks pasar utama BEI. MSCI Indonesia hanya sebagian pasar, jadi proxy pasarnya tetap IHSG (Panduan CAPM bagian 3)"],
             ["J", "BI-Rate (%) per tahun", "Rf harus dari negara dan mata uang yang sama dengan proxy pasar"],
             ["K, L, M", "Kurs, emas, inflasi m-to-m", "Faktor APT kelompok"],
         ], kiri=[1, 2]),
         jebak("Tanggal saham, IHSG, dan faktor harus sejajar. Kalau satu bulan kosong di salah satu seri, hapus bulan itu dari semua seri.",
               "Inflasi dicatat di bulan referensinya, bukan bulan rilis BPS."),
     )},
    {"id": "capm-2", "judul": "Hitung return, Rf bulanan, dan faktor",
     "meta": "Sheet Return, satu rumus ditarik ke seluruh blok",
     "kenapa": f"""<p>Model CAPM, APT, dan Markowitz bekerja dengan return, bukan harga. Baris sheet Return sengaja dibuat {mk('sejajar dengan baris sheet Data')}:
     return Okt 2021 ada di baris 4 di kedua sheet. Akibatnya rumus selalu merujuk baris yang sama dan baris tepat di atasnya, tidak perlu menghitung geser baris.
     Header ditaruh di baris 3, tepat di atas data, karena Data Analysis nanti membaca label dari baris itu.</p>""",
     "blok": T(
         rumus(r"R_{i,t}=\frac{P_{i,t}-P_{i,t-1}}{P_{i,t-1}}\qquad R_{f,t}=\frac{\text{BI-Rate}_t}{100\times 12}\qquad F_{3,t}=\frac{I_t-I_{t-1}}{100}",
               [["P_{i,t}", "harga saham i akhir bulan t"], ["I_t", "inflasi m-to-m bulan t dalam persen"]]),
         sheet("Return", "BCDEFGHIJKLM", ret_rows,
               cat="Isi C4 lalu tarik ke kanan sampai I4 dan ke bawah sampai baris 63 (sel berlatar hijau muda = hasil tarikan). Rekap di baris 65 sampai 67 ditaruh di bawah data pada sheet yang sama, supaya sheet lain cukup mengambil satu sel."),
         tabel(["Yang dicari", "Angka", "Artinya"], [
             ["Rf rata-rata", p(C["Rf"]), "Bunga bebas risiko per bulan selama 60 bulan"],
             ["E(Rm) IHSG", p(C["ERm"]), "Rata-rata return pasar per bulan"],
             ["AM BRMS", p(am["BRMS"]), "Return rata-rata tertinggi, tapi juga paling fluktuatif"],
         ]),
         jebak("Rf harus per bulan, sama dengan return. BI-Rate 5,75% per tahun = 0,479% per bulan, bukan 5,75%.",
               "Rata-rata Rf cukup dibagi 12 sekali. File CAPM kelompok membagi 12 dua kali (GEOMEAN lalu /12) sehingga Rf jadi 0,039%."),
         latihan(q("Harga BBRI Sep 2021 = 2738,75 dan Okt 2021 = 3023,30. Return BBRI Okt 2021 berapa persen?", R["BBRI"][0] * 100, f"(3023,30 − 2738,75) / 2738,75 = {p(R['BBRI'][0])}.", 0.01),
                 q("BI-Rate Sep 2026 = 5,75%. Rf bulan itu berapa persen per bulan?", 5.75 / 12, "5,75 / 100 / 12 = 0,479% per bulan.", 0.002)),
     )},
    {"id": "capm-3", "judul": "Parameter pasar dan premi yang negatif",
     "meta": "Blok Parameter di B2 sheet CAPM, ditangkap sekali dari sheet Return",
     "kenapa": f"""<p>CAPM butuh tiga angka pasar, yaitu Rf, E(Rm), dan selisih keduanya yang disebut {mk('premi risiko pasar')}. Ketiganya ditaruh di blok Parameter
     supaya tabel CAPM di bawahnya cukup merujuk $C$3 dan $C$5, bukan melompat ke sheet lain. Di data ini premi bernilai <b>{p(C['premi'])} per bulan</b>.
     Selama Okt 2021 sampai Sep 2026, menaruh uang di bunga BI rata-rata memberi {p(C['Rf'])} per bulan, sedangkan IHSG hanya {p(C['ERm'])}.</p>""",
     "blok": T(
         sheet("CAPM", "BC", capm_param, cat="Baris 6 sampai 8 dipakai untuk uji t β di langkah 1.5."),
         rumus(r"\text{Premi}=E(R_m)-R_f=" + n(C["ERm"] * 100) + r"\%-" + n(C["Rf"] * 100) + r"\%=" + n(C["premi"] * 100) + r"\%"),
         kartu("Akibat premi negatif yang harus dipahami", f"""<ul>
           <li>Garis SML miring ke bawah. Makin besar β, makin kecil return yang dituntut CAPM.</li>
           <li>E(R) CAPM saham dengan β di atas 1 bisa lebih kecil dari Rf, bahkan negatif (BRMS {p(cs['BRMS']['er_capm'])}).</li>
           <li>Hampir semua saham jadi undervalued karena tuntutannya sangat rendah. Ini bukan salah hitung, tapi kondisi periode data.</li>
           <li>Di evaluasi nanti, Jensen alpha dan Treynor jadi besar untuk portofolio ber-β tinggi.</li></ul>"""),
         catat(f"Rf = {p(C['Rf'])} per bulan, E(Rm) = {p(C['ERm'])} per bulan, premi = {p(C['premi'])} per bulan. Premi negatif artinya pada periode ini pasar saham rata-rata tidak memberi imbalan atas risikonya dibanding aset bebas risiko."),
     )},
    {"id": "capm-4", "judul": "Hitung β dan R² tiap saham",
     "meta": "SLOPE dan RSQ untuk semua saham, Regression ToolPak untuk satu saham sebagai pembanding",
     "kenapa": f"""<p>β mengukur {mk('seberapa ikut arus pasar')} sebuah saham. β = 1 bergerak seirama IHSG, di atas 1 lebih tajam (agresif), di bawah 1 lebih tenang (defensif).
     Ada dua cara mendapatkannya. Cara cepat pakai SLOPE yang bisa ditarik ke kanan untuk semua saham. Cara lengkap pakai Data Analysis Regression,
     yang hasilnya sekaligus berisi standard error dan uji t.</p>""",
     "blok": T(
         rumus(r"R_{i,t}=a_i+\beta_i R_{m,t}+e_{i,t}\qquad \beta_i=\frac{\operatorname{Cov}(R_i,R_m)}{\operatorname{Var}(R_m)}",
               [[r"\beta_i", "kemiringan garis regresi return saham terhadap return IHSG"], ["e_{i,t}", "bagian gerak saham yang tidak dijelaskan pasar"]]),
         sheet("CAPM", "BCDEFGH", capm_tab[:3], cat="Isi C11 dan C12, lalu tarik ke kanan sampai H. Karena kolom IHSG dikunci $I$, yang bergeser hanya kolom saham."),
         {"t": "dialog", "judul": "Regression", "path": "Data > Data Analysis > Regression > OK", "baris": [
             {"seksi": "Input"},
             {"l": "Input Y Range", "v": "Return!$D$3:$D$63", "a": "Return BMRI beserta judulnya di baris 3. Y = saham, karena yang dijelaskan adalah gerak saham."},
             {"l": "Input X Range", "v": "Return!$I$3:$I$63", "a": "Return IHSG beserta judulnya. X = pasar."},
             {"l": "Labels", "cek": True, "a": "Dicentang karena baris 3 berisi nama kolom. Kalau tidak dicentang, judul dibaca sebagai data dan muncul pesan error."},
             {"l": "Constant is Zero", "cek": False, "a": "Jangan dicentang, intersep tetap dihitung."},
             {"l": "Confidence Level", "cek": False},
             {"seksi": "Output options"},
             {"l": "", "radio": ["Output Range", "New Worksheet Ply"], "v": "Output Range"},
             {"l": "Output Range", "v": "'Reg CAPM'!$B$2", "a": "Taruh di sheet sendiri mulai B2, supaya alamat hasil selalu sama (R Square di C6, β di C19)."},
             {"seksi": "Residuals"},
             {"l": "Residuals", "cek": False, "a": "Residual dan plot tidak diperlukan untuk kuis, biarkan kosong supaya output pendek."},
         ]},
         sheet("Reg CAPM", "BCDEFG", [
             [2, cell("SUMMARY OUTPUT", b=1)], [4, cell("Regression Statistics", b=1)],
             [5, "Multiple R", xn(bm["r2"] ** 0.5, 5)], [6, "R Square", cell(xn(bm["r2"], 5), k="R² BMRI. Sama dengan RSQ di C12 sheet CAPM.", hl=1)],
             [8, "Standard Error", xn(bm["s"], 5)], [9, "Observations", "60"], "gap",
             [17, cell("", b=1), cell("Coefficients", b=1), cell("Standard Error", b=1), cell("t Stat", b=1), cell("P-value", b=1)],
             [18, "Intercept", xn(bm["intercept"], 5), xn(bm["se_int"], 5), xn(bm["t_int"], 5), xn(bm["p_int"], 5)],
             [19, "IHSG", cell(xn(bm["beta"], 5), k="Ini β BMRI. Harus sama dengan SLOPE di D11 sheet CAPM.", hl=1), cell(xn(bm["se_beta"], 5), k="se(β), penyebut statistik t."), cell(xn(bm["t_beta"], 5), k="t hitung = β / se(β)."), cell(xn(bm["p_beta"], 6), k="p-value dua arah uji β.")],
         ], cat="Output ToolPak berupa angka tetap, bukan rumus. Kalau data berubah, regresi dijalankan ulang."),
         tabel(["Saham"] + S, [["β"] + [n(cs[s]["beta"]) for s in S], ["R²"] + [n(cs[s]["r2"]) for s in S]], judul="Hasil semua saham"),
         tabel(["Yang dicari", "Angka", "Artinya"], [
             ["β BMRI", n(bm["beta"]), "Saat IHSG naik 1%, return BMRI cenderung naik 0,996%, hampir seirama pasar"],
             ["β BRMS", n(cs["BRMS"]["beta"]), "Paling agresif, geraknya hampir dua kali pasar"],
             ["β UNTR", n(cs["UNTR"]["beta"]), "Paling defensif"],
             ["R² UNTR", n(cs["UNTR"]["r2"]), "Cuma 13% gerak UNTR dijelaskan IHSG, jadi β-nya paling kurang andal"],
         ]),
         jebak("Urutan argumen SLOPE(y, x). Kalau terbalik SLOPE(IHSG, saham), yang dihitung bukan β.",
               "Input Y dan X di Regression harus sama panjang dan sama-sama mulai dari baris judul kalau Labels dicentang."),
         latihan(q("β ASII dibaca dari tabel hasil. Berapa? (3 desimal)", cs["ASII"]["beta"], f"β ASII = {n(cs['ASII']['beta'])}, sedikit di bawah 1.", 0.002, "")),
     )},
    {"id": "capm-5", "judul": "Uji t, apakah β benar-benar ada?",
     "meta": "Uji signifikansi β dari regresi CAPM, contoh BMRI lalu semua saham",
     "kenapa": f"""<p>β yang dihitung dari sampel 60 bulan bisa saja muncul karena kebetulan. Uji t menjawab {mk('apakah pasar benar-benar memengaruhi return saham')}.
     Kalau β tidak signifikan, status undervalued atau overvalued dari CAPM perlu dibaca hati-hati karena dasar pengukurannya lemah.</p>""",
     "blok": T(
         {"t": "uji", "judul": "Uji signifikansi β BMRI", "baris": [
             ["Permasalahan", "Return BMRI diduga bergerak mengikuti IHSG. Perlu dibuktikan apakah pengaruh itu signifikan pada data 60 bulan."],
             ["Tujuan", "Menguji apakah β BMRI berbeda dari nol."],
             ["Hipotesis", r"\(H_0:\beta_{BMRI}=0\), return IHSG tidak berpengaruh terhadap return BMRI.<br>\(H_1:\beta_{BMRI}\neq0\), return IHSG berpengaruh terhadap return BMRI."],
             ["Taraf signifikansi", r"\(\alpha=0{,}05\), uji dua arah"],
             ["Statistik uji", r"\(t=\dfrac{\hat\beta}{se(\hat\beta)}=\dfrac{" + n(bm["beta"]) + "}{" + n(bm["se_beta"]) + "}=" + n(bm["t_beta"]) + r"\)"],
             ["Statistik tabel", r"\(t_{0{,}025;\,58}=" + n(C["t_tab"]) + r"\), Excel <code>=T.INV.2T(0.05,58)</code>"],
             ["Daerah penolakan", r"Tolak \(H_0\) jika \(|t|>" + n(C["t_tab"]) + r"\) atau p-value \(<0{,}05\)"],
             ["Keputusan", r"\(|t|=" + n(bm["t_beta"]) + ">" + n(C["t_tab"]) + r"\) dan p-value \(=" + n(bm["p_beta"], 6) + r"<0{,}05\), maka <b>tolak \(H_0\)</b>."],
             ["Kesimpulan", f"Dengan taraf signifikansi 5%, return IHSG berpengaruh signifikan terhadap return BMRI. β BMRI sebesar {n(bm['beta'])} dapat dipakai untuk valuasi CAPM."],
         ]},
         sheet("CAPM", "BCDEFGH", capm_tab[0:1] + capm_tab[7:11], cat="Tabel lanjutan di bawah status. Isi C17 sampai C20, tarik ke kanan."),
         tabel(["Saham", "β", "se β", "t hitung", "p-value", "Keputusan"],
               [[s, n(cs[s]["beta"]), n(cs[s]["se_beta"]), n(cs[s]["t_beta"]), n(cs[s]["p_beta"], 4), "<b>Tolak H0</b>"] for s in S], judul=f"Semua saham, t tabel {n(C['t_tab'])}"),
         catat("Keenam saham memiliki |t| di atas t tabel, sehingga β semua saham signifikan pada α 5%. Meski signifikan, R² UNTR (0,134) dan BRMS (0,191) kecil, jadi sebagian besar gerak kedua saham dipengaruhi faktor di luar pasar."),
         jebak("Signifikan tidak sama dengan andal. β UNTR signifikan, tapi R²-nya kecil.",
               "Pakai T.INV.2T untuk uji dua arah. T.INV(0.05,58) menghasilkan nilai satu arah yang negatif."),
     )},
    {"id": "capm-6", "judul": "E(R) CAPM, alpha, dan status",
     "meta": "Membandingkan return historis dengan return yang pantas",
     "kenapa": f"""<p>CAPM memberi {mk('return yang pantas')} untuk tiap saham berdasarkan β-nya. Kalau return historis lebih besar dari yang pantas, investor
     mendapat lebih dari yang seharusnya untuk risiko itu, jadi saham dianggap murah (undervalued). Selisihnya disebut α.</p>""",
     "blok": T(
         rumus(r"E(R_i)_{CAPM}=R_f+\beta_i\,[E(R_m)-R_f]\qquad \alpha_i=\bar R_i-E(R_i)_{CAPM}",
               [[r"\bar R_i", "E(R) historis, rata-rata aritmatik return saham"]]),
         rumus(r"\begin{aligned}E(R_{BMRI})_{CAPM}&=" + n(C["Rf"] * 100) + r"\%+" + n(bm["beta"]) + r"\times(" + n(C["premi"] * 100) + r"\%)=" + n(bm["er_capm"] * 100) + r"\%\\ \alpha_{BMRI}&=" + n(bm["er_hist"] * 100) + r"\%-" + n(bm["er_capm"] * 100) + r"\%=" + n(bm["alpha"] * 100) + r"\%\end{aligned}", judul="Contoh BMRI"),
         sheet("CAPM", "BCDEFGH", capm_tab[0:1] + capm_tab[3:7]),
         tabel(["Saham", "E(R) historis", "E(R) CAPM", "α", "Status"],
               [[s, p(cs[s]["er_hist"]), p(cs[s]["er_capm"]), p(cs[s]["alpha"]), "Undervalued"] for s in S], judul="Hasil, % per bulan"),
         catat(f"Keenam saham undervalued (α positif). α terbesar BRMS {p(cs['BRMS']['alpha'])} per bulan, terkecil ASII {p(cs['ASII']['alpha'])}. Keenam saham masuk <b>Set A</b> untuk Markowitz."),
         latihan(q("Dengan Rf 0,433% dan premi −0,388%, berapa E(R) CAPM saham dengan β 1,5?", (C["Rf"] + 1.5 * C["premi"]) * 100, f"0,433% + 1,5 × (−0,388%) = {p(C['Rf'] + 1.5 * C['premi'])}.", 0.003)),
     )},
    {"id": "capm-7", "judul": "Gambar SML dan baca posisinya",
     "meta": "Sheet SML: tabel bantu dua titik garis, lalu grafik scatter",
     "kenapa": f"""<p>SML adalah {mk('daftar harga pasaran')} versi CAPM. Garisnya ditarik dari titik (β = 0, Rf) ke (β = 2, Rf + 2 × premi), dan titik pasar
     (β = 1, E(Rm)) harus jatuh tepat di garis. Saham di atas garis undervalued, di bawah garis overvalued.</p>""",
     "blok": T(
         {"t": "grafik", "jenis": "sml", "judul": "Security Market Line, data Kelompok 4",
          "cat": "Garis turun karena premi negatif. Semua titik saham ada di atas garis."},
         tabel(["Titik", "β", "E(R)", "Rumus E(R)"], [["Rf", "0", p(C["Rf"]), "<code>=CAPM!C3</code>"], ["Ujung garis", "2", p(C["Rf"] + 2 * C["premi"]), "<code>=CAPM!C3+2*CAPM!C5</code>"], ["Pasar", "1", p(C["ERm"]), "<code>=CAPM!C4</code>"]], judul="Tabel bantu garis SML"),
         kartu("Klik-klikan grafik", """<ol>
           <li>Blok β dan E(R) historis semua saham, <code>Insert > Charts > Scatter</code>.</li>
           <li>Klik kanan grafik, <code>Select Data > Add</code>, isi seri SML dengan X = β tabel bantu (0 dan 2), Y = E(R) tabel bantu.</li>
           <li>Klik kanan seri SML, <code>Change Series Chart Type > Scatter with Straight Lines</code>.</li>
           <li>Tambah seri ketiga untuk titik pasar (1; E(Rm)). Cek titik ini jatuh di garis.</li>
           <li>Label kode saham lewat <code>Add Data Labels > Format Data Labels > Value From Cells</code>.</li></ol>"""),
         kartu("Dibawa ke babak berikutnya", tabel(["Angka", "Nilai", "Sel", "Dipakai di"], [
             ["Rf", p(C["Rf"]), "CAPM!C3", "APT (pembanding), Markowitz, evaluasi"],
             ["E(Rm), premi", p(C["ERm"]) + ", " + p(C["premi"]), "CAPM!C4, C5", "Jensen alpha, IHSG acuan"],
             ["β tiap saham", ", ".join(n(cs[s]["beta"], 2) for s in S), "CAPM!C11:H11", "βp, Treynor, Jensen"],
             ["Status", "6 undervalued", "CAPM!C16:H16", "Set A, keputusan APT"]], kiri=[3])["rows"] and "" , "bawaan"),
     )},
]
# isi kartu bawaan pakai tabel html
babak1[-1]["blok"][-1] = {"t": "tabel", "judul": "Dibawa ke babak berikutnya", "head": ["Angka", "Nilai", "Sel", "Dipakai di"], "rows": [
    ["Rf", p(C["Rf"]), "CAPM!C3", "Markowitz, evaluasi"],
    ["E(Rm) dan premi", p(C["ERm"]) + " dan " + p(C["premi"]), "CAPM!C4, C5", "Jensen alpha, IHSG acuan"],
    ["β tiap saham", ", ".join(f"{s} {n(cs[s]['beta'], 2)}" for s in S), "CAPM!C11:H11", "βp, Treynor, Jensen"],
    ["Status", "6 undervalued", "CAPM!C16:H16", "Set A, keputusan APT"]], "kiri": [1, 3]}

# =====================================================================
# BABAK 2 APT
# =====================================================================
korF = A["korF"]
reg1_col = {s: "BLVAFAPAZ"[0] for s in S}
OUT = {"BBRI": ("B", "C", "D", "E", "F", "G"), "BMRI": ("L", "M", "N", "O", "P", "Q"), "BBNI": ("V", "W", "X", "Y", "Z", "AA"),
       "ASII": ("AF", "AG", "AH", "AI", "AJ", "AK"), "UNTR": ("AP", "AQ", "AR", "AS", "AT", "AU"), "BRMS": ("AZ", "BA", "BB", "BC", "BD", "BE")}
br = r1["BBRI"]
apt_param = [[2, cell("Parameter", b=1), cell("Nilai", b=1)],
             [3, "λ0", cell(xp(r2["b"][0]), "=C39", "Intercept regresi kedua (output di B23, baris Intercept = 39).", hl=1)],
             [4, "λ1 kurs", cell(xp(r2["b"][1]), "=C40", hl=1)], [5, "λ2 emas", cell(xp(r2["b"][2]), "=C41", hl=1)], [6, "λ3 inflasi", cell(xp(r2["b"][3]), "=C42", hl=1)],
             [7, "α uji", 0.05], [8, "n periode", cell("60", "=COUNT(Return!C4:C63)")],
             [9, "F tabel reg1", cell(xn(A["F_tab1"]), "=F.INV.RT(C7,3,C8-4)", "df1 = 3 faktor, df2 = n − k − 1 = 60 − 3 − 1 = 56.")],
             [10, "t tabel reg1", cell(xn(A["t_tab1"]), "=T.INV.2T(C7,C8-4)")],
             [11, "F tabel reg2", cell(xn(A["F_tab2"]), "=F.INV.RT(C7,3,COUNT(C15:C20)-4)", "Regresi kedua memakai 6 saham sebagai observasi, df2 = 6 − 3 − 1 = 2.")],
             [12, "t tabel reg2", cell(xn(A["t_tab2"]), "=T.INV.2T(C7,COUNT(C15:C20)-4)")]]


def apt_row(i, s):
    o = OUT[s]; rr = 15 + i
    a = aps[s]
    return [rr, cell(s, b=1), cell(xp(a["er_geo"]), f"=Return!{KOL6[i]}66", "Rata-rata geometrik dari baris 66 sheet Return. Diketik per baris karena saham di sheet Return tersusun ke kanan." if i == 0 else None),
            cell(xn(r1[s]["b"][0]), f"=Reg1!{o[1]}19", "b1 dari output Regression saham ini, baris 19 kolom Coefficients." if i == 0 else None),
            cell(xn(r1[s]["b"][1]), f"=Reg1!{o[1]}20"), cell(xn(r1[s]["b"][2]), f"=Reg1!{o[1]}21"), cell(xn(r1[s]["r2"]), f"=Reg1!{o[1]}6"),
            cell(xp(a["er_apt"]), f"=$C$3+D{rr}*$C$4+E{rr}*$C$5+F{rr}*$C$6", "λ0 + b1λ1 + b2λ2 + b3λ3. λ dikunci $C$3 sampai $C$6, lalu tarik ke bawah." if i == 0 else None, d=1),
            cell(xp(a["alpha"]), f"=C{rr}-H{rr}", d=1, hl=1), cell(a["status"], f'=IF(I{rr}>0,"Undervalued","Overvalued")', d=1),
            cell("Undervalued", f"=CAPM!{KOL6[i]}16")]


apt_tab = [[14, cell("Saham", b=1), cell("E(R) geo", b=1), cell("b1 kurs", b=1), cell("b2 emas", b=1), cell("b3 inflasi", b=1), cell("R² reg1", b=1),
            cell("E(R) APT", b=1), cell("α APT", b=1), cell("Status APT", b=1), cell("Status CAPM", b=1)]] + [apt_row(i, s) for i, s in enumerate(S)]
apt_tab.append([21, cell("Cek Σα", b=1), "", "", "", "", "", "", cell(xn(A["sum_alpha"], 6), "=SUM(I15:I20)", "Jumlah α harus ≈ 0 karena α adalah residual regresi kedua.", b=1)])

reg1_sheet = [[2, cell("SUMMARY OUTPUT", b=1), "", "", "", "", "", "", "", "", cell("SUMMARY OUTPUT", b=1)],
              [6, "R Square", cell(xn(br["r2"], 5), k="R² BBRI regresi pertama.", hl=1), "", "", "", "", "", "", "R Square", cell(xn(r1["BMRI"]["r2"], 5), hl=1)],
              "gap",
              [12, "", cell("df", b=1), cell("SS", b=1), cell("MS", b=1), cell("F", b=1), cell("Significance F", b=1), "", "", "", cell("df", b=1)],
              [13, "Regression", "3", xn(br["F"] * 0 + 0, 0) if False else "", "", cell(xn(br["F"], 5), k="F hitung uji simultan BBRI.", hl=1), cell(xn(br["pF"], 5), k="p-value uji F."), "", "", "Regression", "3"],
              "gap",
              [17, "", cell("Coefficients", b=1), cell("Standard Error", b=1), cell("t Stat", b=1), cell("P-value", b=1), "", "", "", "", cell("Coefficients", b=1)],
              [18, "Intercept", xn(br["a"], 5), xn(br["se"][0], 5), xn(br["t"][0], 5), xn(br["p"][0], 5), "", "", "", "Intercept", xn(r1["BMRI"]["a"], 5)],
              [19, "F1 kurs", cell(xn(br["b"][0], 5), k="b1 BBRI.", hl=1), xn(br["se"][1], 5), xn(br["t"][1], 5), xn(br["p"][1], 5), "", "", "", "F1 kurs", cell(xn(r1["BMRI"]["b"][0], 5), hl=1)],
              [20, "F2 emas", cell(xn(br["b"][1], 5), hl=1), xn(br["se"][2], 5), xn(br["t"][2], 5), xn(br["p"][2], 5), "", "", "", "F2 emas", cell(xn(r1["BMRI"]["b"][1], 5), hl=1)],
              [21, "F3 inflasi", cell(xn(br["b"][2], 5), hl=1), xn(br["se"][3], 5), xn(br["t"][3], 5), xn(br["p"][3], 5), "", "", "", "F3 inflasi", cell(xn(r1["BMRI"]["b"][2], 5), hl=1)]]

reg2_sheet = [[23, cell("SUMMARY OUTPUT", b=1)], [27, "R Square", cell(xn(r2["r2"], 5), hl=1)], "gap",
              [33, "", cell("df", b=1), cell("SS", b=1), cell("MS", b=1), cell("F", b=1), cell("Significance F", b=1)],
              [34, "Regression", "3", xn(r2["ssr"], 7), xn(r2["ssr"] / 3, 7), cell(xn(r2["F"], 5), hl=1), cell(xn(r2["pF"], 5), hl=1)],
              [35, "Residual", "2", xn(r2["sse"], 7), xn(r2["sse"] / 2, 7)], "gap",
              [38, "", cell("Coefficients", b=1), cell("Standard Error", b=1), cell("t Stat", b=1), cell("P-value", b=1)]] + \
             [[39 + j, lab, cell(xn(r2["b"][j], 5), k=f"{['λ0', 'λ1', 'λ2', 'λ3'][j]} per bulan.", hl=1), xn(r2["se"][j], 5), xn(r2["t"][j], 5), xn(r2["p"][j], 5)]
              for j, lab in enumerate(["Intercept", "b1 kurs", "b2 emas", "b3 inflasi"])]

lam_txt = ["λ0", "λ1 kurs", "λ2 emas", "λ3 inflasi"]
babak2 = [
    {"id": "apt-1", "judul": "Siapkan faktor dan cek korelasinya",
     "meta": "Faktor sudah dihitung di kolom K sampai M sheet Return",
     "kenapa": f"""<p>CAPM hanya memakai satu sumber risiko, yaitu pasar. APT meminta {mk('pendapat kedua dari beberapa patokan')} sekaligus. Kelompok 4 memakai
     return kurs USD/IDR, return emas, dan kejutan inflasi. Faktor berbentuk harga dipakai return-nya, faktor bukan harga dipakai kejutannya. Sebelum regresi,
     korelasi antarfaktor dicek. Kalau ada pasangan dengan |r| di atas 0,7, salah satunya diganti supaya b tidak saling tumpang tindih.</p>""",
     "blok": T(
         tabel(["Faktor", "Definisi", "Rumus baris 4", "Rata-rata"], [
             ["F1 kurs", "Return, positif = rupiah melemah", "<code>=(Data!K4-Data!K3)/Data!K3</code>", p(A["meanF"][0])],
             ["F2 emas", "Return harga emas", "<code>=(Data!L4-Data!L3)/Data!L3</code>", p(A["meanF"][1])],
             ["F3 inflasi", "Kejutan = inflasi bulan ini − bulan lalu", "<code>=(Data!M4-Data!M3)/100</code>", n(A["meanF"][2], 5)]], kiri=[1]),
         sheet("Return", "BCDE", [[69, cell("Korelasi", b=1), cell("F1 kurs", b=1), cell("F2 emas", b=1), cell("F3 inflasi", b=1)],
                                  [70, cell("F1 kurs", b=1), "1"], [71, cell("F2 emas", b=1), cell(xn(korF[1][0]), "=CORREL(K4:K63,L4:L63)", "Korelasi kurs dan emas."), "1"],
                                  [72, cell("F3 inflasi", b=1), cell(xn(korF[2][0]), "=CORREL(K4:K63,M4:M63)"), cell(xn(korF[2][1]), "=CORREL(L4:L63,M4:M63)"), "1"]],
               cat="Bisa juga pakai Data Analysis > Correlation dengan Input Range K3:M63 dan Labels dicentang."),
         catat(f"Korelasi antarfaktor paling besar |{n(korF[1][0])}| (kurs dan emas), jauh di bawah 0,7. Ketiga faktor layak dipakai bersama."),
         jebak("Input X Range regresi harus satu blok yang menyatu, jadi F1, F2, F3 wajib bersebelahan (K, L, M).",
               "Inflasi jangan dipakai mentah. Yang masuk model adalah kejutannya, dibagi 100 supaya desimal."),
     )},
    {"id": "apt-2", "judul": "Regresi pertama untuk kepekaan tiap saham (b)",
     "meta": "Data Analysis Regression dijalankan sekali per saham, deret waktu 60 bulan",
     "kenapa": f"""<p>Regresi pertama mencari {mk('seberapa peka tiap saham')} terhadap tiap faktor. Satu saham, satu regresi, jadi untuk enam saham ToolPak dijalankan
     enam kali. Output semua saham ditaruh berjajar ke kanan di sheet Reg1 dengan jarak 10 kolom, supaya posisi barisnya selalu sama, yaitu R² di baris 6, b1 sampai b3 di baris 19 sampai 21.</p>""",
     "blok": T(
         rumus(r"R_{i,t}=a_i+b_{i1}F_{1,t}+b_{i2}F_{2,t}+b_{i3}F_{3,t}+e_{i,t}", [["b_{ik}", "kepekaan saham i terhadap faktor k"]]),
         {"t": "dialog", "judul": "Regression", "path": "Data > Data Analysis > Regression > OK", "baris": [
             {"seksi": "Input"},
             {"l": "Input Y Range", "v": "Return!$C$3:$C$63", "a": "Return BBRI beserta judul. Untuk BMRI ganti jadi D3:D63, dan seterusnya."},
             {"l": "Input X Range", "v": "Return!$K$3:$M$63", "a": "Ketiga faktor sekaligus beserta judul, satu blok."},
             {"l": "Labels", "cek": True, "a": "Dicentang supaya output memakai nama F1 kurs, F2 emas, F3 inflasi."},
             {"l": "Constant is Zero", "cek": False},
             {"seksi": "Output options"},
             {"l": "Output Range", "v": "Reg1!$B$2", "a": "BBRI di B2, BMRI di L2, BBNI di V2, ASII di AF2, UNTR di AP2, BRMS di AZ2. Jarak 10 kolom membuat baris hasil selalu sama."},
             {"l": "Residuals", "cek": False}]},
         sheet("Reg1", "BCDEFGHIJKLM", reg1_sheet, cat="Tampilan dua output pertama, BBRI di B dan BMRI di L. Klik sel berlatar kuning untuk melihat keterangan."),
         tabel(["Saham", "Output mulai", "R²", "b1", "b2", "b3"], [[s, OUT[s][0] + "2", OUT[s][1] + "6", OUT[s][1] + "19", OUT[s][1] + "20", OUT[s][1] + "21"] for s in S], judul="Alamat hasil di sheet Reg1"),
         tabel(["Saham", "a", "b1 kurs", "b2 emas", "b3 inflasi", "R²"], [[s, n(r1[s]["a"], 4), n(r1[s]["b"][0]), n(r1[s]["b"][1]), n(r1[s]["b"][2]), n(r1[s]["r2"])] for s in S], judul="Ringkasan regresi pertama"),
         tabel(["Yang dicari", "Angka", "Artinya"], [
             ["b1 BBRI", n(br["b"][0]), "Saat rupiah melemah 1%, return BBRI cenderung turun 1,412%"],
             ["b2 BRMS", n(r1["BRMS"]["b"][1]), "Saham tambang emas, naik 1,808% tiap emas naik 1%"],
             ["b3 BRMS", n(r1["BRMS"]["b"][2]), "Kejutan inflasi 0,1 poin persen menurunkan return BRMS sekitar 0,86%"],
             ["R² UNTR", n(r1["UNTR"]["r2"]), "Faktor makro hampir tidak menjelaskan gerak UNTR"]], kiri=[2]),
         kartu("Cara cepat dengan LINEST", "<p>Kalau waktu mepet, b bisa diambil tanpa ToolPak. Koefisien LINEST keluar terbalik, faktor paling kanan di kolom 1.</p>" +
               "<ul><li>b3 inflasi <code>=INDEX(LINEST(Return!C4:C63,Return!$K$4:$M$63,TRUE,TRUE),1,1)</code></li><li>b2 emas kolom 2, b1 kurs kolom 3, intersep kolom 4</li><li>R² <code>=INDEX(LINEST(...),3,1)</code>, F hitung baris 4 kolom 1</li></ul>"),
     )},
    {"id": "apt-3", "judul": "Uji F dan uji t regresi pertama",
     "meta": "Apakah faktor makro benar-benar memengaruhi return tiap saham?",
     "kenapa": f"""<p>Output Regression sudah membawa dua uji. Uji F menjawab {mk('apakah ketiga faktor bersama-sama berpengaruh')}, uji t menjawab faktor mana
     yang berpengaruh sendiri-sendiri. Hasilnya dipakai untuk membaca seberapa andal b tiap saham sebelum masuk regresi kedua.</p>""",
     "blok": T(
         {"t": "uji", "judul": "Uji F simultan, contoh BBRI", "baris": [
             ["Permasalahan", "Return BBRI diduga dipengaruhi kurs, emas, dan kejutan inflasi."],
             ["Tujuan", "Menguji apakah minimal satu faktor berpengaruh terhadap return BBRI."],
             ["Hipotesis", r"\(H_0:b_1=b_2=b_3=0\), tidak ada faktor yang berpengaruh.<br>\(H_1:\) minimal ada satu \(b_k\neq0\), minimal satu faktor berpengaruh."],
             ["Taraf signifikansi", r"\(\alpha=0{,}05\)"],
             ["Statistik uji", r"\(F=\dfrac{MS_{reg}}{MS_{res}}=" + n(br["F"]) + r"\)"],
             ["Statistik tabel", r"\(F_{0{,}05;\,3;\,56}=" + n(A["F_tab1"]) + r"\), Excel <code>=F.INV.RT(0.05,3,56)</code>"],
             ["Daerah penolakan", r"Tolak \(H_0\) jika \(F>" + n(A["F_tab1"]) + r"\) atau Significance F \(<0{,}05\)"],
             ["Keputusan", r"\(F=" + n(br["F"]) + ">" + n(A["F_tab1"]) + r"\), Significance F \(=" + n(br["pF"], 4) + r"\), maka <b>tolak \(H_0\)</b>."],
             ["Kesimpulan", f"Minimal satu faktor makro berpengaruh signifikan terhadap return BBRI. Ketiga faktor menjelaskan {n(br['r2'] * 100, 1)}% gerak BBRI."]]},
         {"t": "uji", "judul": "Uji t parsial, contoh b2 emas BBRI", "baris": [
             ["Hipotesis", r"\(H_0:b_2=0\), return emas tidak berpengaruh terhadap return BBRI.<br>\(H_1:b_2\neq0\), return emas berpengaruh."],
             ["Statistik uji", r"\(t=b_2/se(b_2)=" + n(br["b"][1]) + "/" + n(br["se"][2]) + "=" + n(br["t"][2]) + r"\)"],
             ["Statistik tabel", r"\(t_{0{,}025;\,56}=" + n(A["t_tab1"]) + r"\)"],
             ["Keputusan", r"\(|t|=" + n(br["t"][2]) + ">" + n(A["t_tab1"]) + r"\), p-value \(" + n(br["p"][2]) + r"\), maka <b>tolak \(H_0\)</b>."],
             ["Kesimpulan", "Return emas berpengaruh signifikan terhadap return BBRI pada α 5%."]]},
         tabel(["Saham", "F hitung", "Sig F", "Uji F", "Faktor signifikan (uji t)"],
               [[s, n(r1[s]["F"]), n(r1[s]["pF"], 4), "<b>Tolak H0</b>" if r1[s]["F"] > A["F_tab1"] else "Gagal tolak",
                 ", ".join(nm for nm, pv in zip(["kurs", "emas", "inflasi"], r1[s]["p"][1:]) if pv < 0.05) or "tidak ada"] for s in S],
               judul=f"Semua saham, F tabel {n(A['F_tab1'])}, t tabel {n(A['t_tab1'])}"),
         catat("BBRI, BBNI, dan BRMS dipengaruhi faktor makro secara simultan. BMRI, ASII, dan UNTR tidak, sehingga b ketiga saham itu kurang andal dan valuasi APT-nya dibaca hati-hati."),
     )},
    {"id": "apt-4", "judul": "E(R) geometrik untuk regresi kedua",
     "meta": "APT memakai rata-rata geometrik, beda dari CAPM",
     "kenapa": f"""<p>Panduan APT meminta E(R) tiap saham dihitung dengan {mk('rata-rata geometrik')}, yaitu laju pertumbuhan majemuk per bulan. Nilainya selalu lebih kecil
     atau sama dengan rata-rata aritmatik, dan selisihnya makin besar kalau saham makin fluktuatif. Baris 66 sheet Return sudah menyiapkannya.</p>""",
     "blok": T(
         rumus(r"E(R_i)_{geo}=\Big[\prod_{t=1}^{n}(1+R_{i,t})\Big]^{1/n}-1"),
         tabel(["Saham", "AM (CAPM)", "Geometrik (APT)", "Selisih"], [[s, p(am[s]), p(A["geo"][s]), p(am[s] - A["geo"][s])] for s in S], judul="AM dan geometrik, % per bulan", sorot=[5]),
         catat("BRMS punya selisih AM dan geometrik paling besar (1,79 poin persen) karena paling fluktuatif."),
         jebak("Karena dasarnya beda, α CAPM dan α APT tidak dibandingkan besarnya. Yang dibandingkan cukup statusnya (Panduan APT bagian 7).",
               "GEOMEAN(1+C4:C63) di Excel lama wajib Ctrl+Shift+Enter. Kalau ragu, pakai versi EXP(SUMPRODUCT(LN(1+C4:C63))/COUNT(C4:C63))-1."),
     )},
    {"id": "apt-5", "judul": "Regresi kedua untuk premi tiap faktor (λ)",
     "meta": "Satu regresi lintas saham, 6 observasi",
     "kenapa": f"""<p>Regresi kedua bertanya {mk('berapa imbalan pasar untuk tiap satuan kepekaan')}. Kali ini observasinya saham, bukan bulan. E(R) geometrik
     enam saham diregresikan terhadap b1, b2, b3 mereka. Koefisien yang keluar adalah λ. λ0 berperan sebagai Rf versi APT, jadi BI-Rate tidak dipakai lagi di sini.</p>""",
     "blok": T(
         rumus(r"E(R_i)_{geo}=\lambda_0+\lambda_1b_{i1}+\lambda_2b_{i2}+\lambda_3b_{i3}+u_i"),
         sheet("APT", "BCDEFGHIJK", apt_tab[:7], cat="Tabel ringkas di sheet APT. Kolom C sampai F jadi input regresi kedua, jadi urutannya harus E(R) lalu b1, b2, b3 bersebelahan."),
         {"t": "dialog", "judul": "Regression", "path": "Data > Data Analysis > Regression > OK", "baris": [
             {"l": "Input Y Range", "v": "$C$14:$C$20", "a": "E(R) geometrik enam saham beserta judul di baris 14."},
             {"l": "Input X Range", "v": "$D$14:$F$20", "a": "b1, b2, b3 enam saham beserta judul."},
             {"l": "Labels", "cek": True},
             {"l": "Output Range", "v": "$B$23", "a": "Di bawah tabel ringkas. λ0 sampai λ3 jatuh di C39:C42, lalu ditangkap ke blok Parameter C3:C6."}]},
         sheet("APT", "BCDEFG", reg2_sheet),
         tabel(["λ", "Nilai per bulan", "Arti"], [
             ["λ0", p(r2["b"][0]), "Return saham yang tidak peka ke semua faktor, Rf versi APT"],
             ["λ1 kurs", p(r2["b"][1]), "Saham yang lebih peka kurs diberi imbalan lebih tinggi"],
             ["λ2 emas", p(r2["b"][2]), "Negatif, kepekaan emas berperan sebagai lindung nilai"],
             ["λ3 inflasi", p(r2["b"][3]), "Negatif, kecil"]], kiri=[2]),
     )},
    {"id": "apt-6", "judul": "Uji F dan uji t regresi kedua",
     "meta": "Apakah ada faktor yang diberi premi secara signifikan?",
     "kenapa": f"""<p>Regresi kedua hanya punya 6 observasi dengan 4 parameter, jadi derajat bebas residualnya {mk('hanya 2')}. Nilai tabelnya jadi sangat besar
     dan uji sulit menolak H0. R² tinggi tidak otomatis berarti modelnya signifikan.</p>""",
     "blok": T(
         {"t": "uji", "judul": "Uji F regresi kedua", "baris": [
             ["Permasalahan", "Perlu diketahui apakah kepekaan terhadap faktor makro menjelaskan perbedaan return antarsaham."],
             ["Tujuan", "Menguji apakah minimal satu premi faktor λ berbeda dari nol."],
             ["Hipotesis", r"\(H_0:\lambda_1=\lambda_2=\lambda_3=0\), tidak ada faktor yang diberi premi.<br>\(H_1:\) minimal satu \(\lambda_k\neq0\)."],
             ["Statistik uji", r"\(F=" + n(r2["F"]) + r"\), Significance F \(=" + n(r2["pF"]) + r"\)"],
             ["Statistik tabel", r"\(F_{0{,}05;\,3;\,2}=" + n(A["F_tab2"]) + r"\)"],
             ["Daerah penolakan", r"Tolak \(H_0\) jika \(F>" + n(A["F_tab2"]) + r"\)"],
             ["Keputusan", r"\(F=" + n(r2["F"]) + "<" + n(A["F_tab2"]) + r"\), maka <b>gagal tolak \(H_0\)</b>."],
             ["Kesimpulan", f"Pada α 5%, belum ada bukti faktor kurs, emas, dan inflasi diberi premi. R² {n(r2['r2'])} terlihat tinggi, tapi dengan 6 saham dan df 2 hasil ini belum signifikan."]]},
         tabel(["λ", "Koefisien", "t Stat", "p-value", "Keputusan (t tabel " + n(A["t_tab2"]) + ")"],
               [[lam_txt[j], p(r2["b"][j]), n(r2["t"][j]), n(r2["p"][j]), "Gagal tolak H0"] for j in range(4)], judul="Uji t tiap λ"),
         catat(f"Tidak ada λ yang signifikan pada α 5% (p-value terkecil λ0 = {n(r2['p'][0])}). Valuasi APT tetap bisa dihitung sebagai bahan pertimbangan, tetapi premi faktornya belum stabil karena jumlah saham sedikit."),
         jebak("df regresi kedua = jumlah saham − jumlah faktor − 1, bukan 60 − 4.",
               "Panduan mensyaratkan jumlah saham minimal faktor + 2. Dengan 3 faktor, minimal 5 saham. Kelompok 4 punya 6."),
     )},
    {"id": "apt-7", "judul": "Valuasi APT dan penentuan Set B",
     "meta": "E(R) APT, α, cek Σα, lalu gabung dengan status CAPM",
     "kenapa": f"""<p>Dengan λ di tangan, tiap saham punya {mk('return yang pantas versi APT')}. Saham dengan return geometrik di atas angka itu undervalued.
     Karena α adalah residual regresi kedua, jumlahnya pasti nol, jadi APT {mk('selalu menghasilkan saham overvalued')}. Berbeda dari CAPM periode ini yang semua undervalued.</p>""",
     "blok": T(
         rumus(r"\begin{aligned}E(R_{ASII})_{APT}&=\lambda_0+b_1\lambda_1+b_2\lambda_2+b_3\lambda_3\\&=" + n(r2["b"][0] * 100) + r"\%+(" + n(r1["ASII"]["b"][0]) + r")(" + n(r2["b"][1] * 100) + r"\%)+(" + n(r1["ASII"]["b"][1]) + r")(" + n(r2["b"][2] * 100) + r"\%)+(" + n(r1["ASII"]["b"][2]) + r")(" + n(r2["b"][3] * 100) + r"\%)\\&=" + n(aps["ASII"]["er_apt"] * 100) + r"\%\\ \alpha_{ASII}&=" + n(aps["ASII"]["er_geo"] * 100) + r"\%-" + n(aps["ASII"]["er_apt"] * 100) + r"\%=" + n(aps["ASII"]["alpha"] * 100) + r"\%\end{aligned}", judul="Contoh ASII"),
         sheet("APT", "BCDEFGHIJK", [apt_tab[0]] + apt_tab[1:], cat="Isi H15 sampai J15 lalu tarik ke bawah. Kolom K mengambil status dari sheet CAPM."),
         {"t": "grafik", "jenis": "apt", "judul": "E(R) geometrik terhadap E(R) APT", "cat": "Titik di atas garis Y = X undervalued. ASII satu-satunya di bawah garis."},
         tabel(["Saham", "Status APT", "Status CAPM", "Keputusan (Panduan APT bagian 7)"],
               [[s, aps[s]["status"], "Undervalued", "Kandidat kuat" if aps[s]["status"] == "Undervalued" else "Pantau, keluar dari Set B"] for s in S], sorot=[3]),
         catat(f"Menurut APT, BMRI paling undervalued (α {p(aps['BMRI']['alpha'])}), ASII satu-satunya overvalued (α {p(aps['ASII']['alpha'])}). Σα = 0. <b>Set B</b> berisi BBRI, BMRI, BBNI, UNTR, BRMS."),
         latihan(q("Berapa α APT BMRI dalam persen per bulan?", aps["BMRI"]["alpha"] * 100, f"α BMRI = {p(aps['BMRI']['alpha'])}.", 0.003)),
         {"t": "tabel", "judul": "Dibawa ke babak berikutnya", "head": ["Set", "Isi", "Dasar"], "rows": [["Set A (CAPM)", ", ".join(d["setA"]), "α CAPM > 0"], ["Set B (APT)", ", ".join(d["setB"]), "α APT > 0"]]},
     )},
]

# =====================================================================
# BABAK 3 MARKOWITZ
# =====================================================================
covA = np.array(MA["cov"]); korA = np.array(MA["kor"]); kodeA = MA["kode"]
cov_blokA = [[13, ""] + [cell(s, b=1) for s in kodeA]]
for i, s in enumerate(kodeA):
    cov_blokA.append([14 + i, cell(s, b=1)] + [xn(covA[i][j], 6) if j <= i else "" for j in range(6)])
cov_blokC = [[22, ""] + [cell(s, b=1) for s in kodeA]]
for i, s in enumerate(kodeA):
    cov_blokC.append([23 + i, cell(s, b=1)] + [cell(xn(covA[i][j], 6), f"=IF({KOL6[j]}{14 + i}=\"\",{'KLMNOP'[j]}{14 + i},{KOL6[j]}{14 + i})" if True else None,
                                                     "Kalau sel blok A kosong (segitiga atas), ambil dari blok B hasil transpose. Kalau terisi, pakai blok A. Tulis di C23 lalu tarik sampai H28." if (i == 0 and j == 0) else None,
                                                     d=1, hl=(i == j)) for j in range(6)])
gA = MA["gmv"]; gB = MB["gmv"]
input_param = [[2, cell("Parameter", b=1), cell("Nilai", b=1)],
               [3, "Rf", cell(xp(C["Rf"]), "=CAPM!C3", "Ditangkap sekali dari CAPM.", hl=1)],
               [4, "E(Rm)", cell(xp(C["ERm"]), "=CAPM!C4", hl=1)], [5, "Premi", cell(xp(C["premi"]), "=C4-C3", hl=1)],
               "gap",
               [7, cell("Ukuran", b=1)] + [cell(s, b=1) for s in kodeA],
               [8, cell("E(Ri)", b=1)] + [cell(xp(MA["mu"][j]), f"=Return!{KOL6[j]}65", "Rata-rata aritmatik (Panduan Week 13 langkah 1.2), dari baris 65 sheet Return. Tarik ke kanan." if j == 0 else None, d=1) for j in range(6)],
               [9, cell("β", b=1)] + [cell(xn(MA["beta"][j]), f"=CAPM!{KOL6[j]}11", "β dari CAPM, dipakai untuk βp di evaluasi." if j == 0 else None, d=1) for j in range(6)],
               [10, cell("σi", b=1)] + [cell(xp(MA["sd"][j]), f"=SQRT({KOL6[j]}{23 + j})", "Akar diagonal matriks kovarians penuh. Diketik per saham karena letak diagonal bergeser (C23, D24, E25, ...)." if j == 0 else None) for j in range(6)]]

model = [[30, cell("Model", b=1)] + [cell(s, b=1) for s in kodeA] + [cell("Total", b=1)],
         [31, cell("w", b=1)] + [cell("0.1667", "=1/6", "Bobot awal 1/N. Solver yang nanti mengubah sel C31:H31." if j == 0 else None, d=1) for j in range(6)] + [cell("1.0000", "=SUM(C31:H31)", "Σw, dikendalai = 1 di Solver.", hl=1)],
         "gap",
         [33, cell("E(Rp)", b=1), cell(xp(MA["eq"]["erp"]), "=SUMPRODUCT(C31:H31,C8:H8)", "Σ wi E(Ri).", hl=1)],
         [34, cell("σp²", b=1), cell(xn(MA["eq"]["sp"] ** 2, 6), "=MMULT(MMULT(C31:H31,C23:H28),TRANSPOSE(C31:H31))", "w · Cov · w′. Di Excel lama, akhiri dengan Ctrl+Shift+Enter. Di Excel 365 cukup Enter.")],
         [35, cell("σp", b=1), cell(xp(MA["eq"]["sp"]), "=SQRT(C34)", "Sel inilah yang diminimumkan Solver.", hl=1)],
         [36, cell("Target R*", b=1), cell("", k="Dikosongkan dulu. Diisi target ke-k saat membentuk frontier.")],
         [37, cell("βp", b=1), cell(xn(MA["eq"]["bp"]), "=SUMPRODUCT(C31:H31,C9:H9)")],
         [38, cell("Sharpe", b=1), cell(xn(MA["eq"]["sharpe"]), "=(C33-$C$3)/C35")]]

solver = lambda target: {"t": "dialog", "judul": "Solver Parameters", "path": "Data > Solver", "tombol": ["Solve", "Close"], "baris": [
    {"l": "Set Objective", "v": "$C$35", "a": "Sel σp. Yang dicari portofolio dengan risiko terkecil."},
    {"l": "To", "radio": ["Max", "Min", "Value Of"], "v": "Min", "a": "Pilih Min."},
    {"l": "By Changing Variable Cells", "v": "$C$31:$H$31", "a": "Sel bobot enam saham."},
    {"l": "Subject to the Constraints", "daftar": ["$I$31 = 1", "$C$31:$H$31 >= 0"] + (["$C$33 = $C$36"] if target else []),
     "a": "Klik Add untuk tiap kendala. Total bobot = 1, bobot ≥ 0 karena tanpa short selling." + (" Untuk frontier tambahkan E(Rp) = target R* di C36." if target else "")},
    {"l": "Make Unconstrained Variables Non-Negative", "cek": True, "a": "Centang. Sama dengan kendala w ≥ 0, jadi aman dobel."},
    {"l": "Select a Solving Method", "v": "GRG Nonlinear", "a": "σp fungsi kuadrat bobot, jadi nonlinear. Simplex LP tidak bisa."}]}

opsi = {"t": "dialog", "judul": "Options (GRG Nonlinear)", "path": "Solver Parameters > Options > All Methods", "baris": [
    {"l": "Constraint Precision", "v": "0.0000001", "a": "Return bulanan dalam desimal sangat kecil. Presisi bawaan 0.000001 kadang membuat kendala E(Rp) = R* tidak tepat terpenuhi."},
    {"l": "Use Automatic Scaling", "cek": True, "a": "Biarkan tercentang."},
    {"l": "Show Iteration Results", "cek": False}]}

fr_head = ["No", "Target R*"] + ["w " + s for s in kodeA] + ["E(Rp)", "σp", "Status"]


def fr_rows(mw, pilih):
    rows, sor = [], []
    allr = mw["frontier"]
    for r in allr:
        if r["no"] not in pilih: continue
        rows.append([str(r["no"]), p(r["target"])] + [p(w, 1) for w in r["w"]] + [p(r["erp"]), p(r["sp"]), r["status"]])
        if r["no"] == mw["best"]["sharpe"]: sor.append(len(rows) - 1)
    g = mw["gmv"]
    pos = next(i for i, x in enumerate(rows) if float(x[0]) > [r["no"] for r in allr if r["status"] == "tidak efisien"][-1])
    rows.insert(pos, ["GMV", "–"] + [p(w, 1) for w in g["w"]] + [p(g["erp"]), p(g["sp"]), "batas"])
    sor = [s + 1 if s >= pos else s for s in sor] + [pos]
    return rows, sor


pil = [1, 2, 3, 4, 5, 8, 9, 12, 13, 14, 17, 21, 25]
frA_rows, frA_sor = fr_rows(MA, pil)
frB_rows, frB_sor = fr_rows(MB, pil)
frB_head = ["No", "Target R*"] + ["w " + s for s in MB["kode"]] + ["E(Rp)", "σp", "Status"]
bestA = next(r for r in MA["frontier"] if r["no"] == MA["best"]["sharpe"])
bestB = next(r for r in MB["frontier"] if r["no"] == MB["best"]["sharpe"])
inef_A = 25 - MA["n_efisien"]; inef_B = 25 - MB["n_efisien"]

frontier_sheet = [[2, cell("Parameter", b=1), cell("Nilai", b=1)],
                  [3, "Rf", cell(xp(C["Rf"]), "='Input A'!C3", hl=1)], [4, "Premi", cell(xp(C["premi"]), "='Input A'!C5", hl=1)],
                  [5, "Emin", cell(xp(MA["emin"]), "=MIN('Input A'!C8:H8)", "E(Ri) terkecil. Tanpa short selling, return terendah yang bisa dicapai = 100% di saham ini.", hl=1)],
                  [6, "Emax", cell(xp(MA["emax"]), "=MAX('Input A'!C8:H8)", hl=1)], [7, "K", "25"],
                  [8, "Δ", cell(xp(MA["delta"], 4), "=(C6-C5)/(C7-1)", "Dibagi K − 1 = 24 supaya tepat 25 target dari Emin sampai Emax.", hl=1)],
                  "gap",
                  [12, cell("No", b=1), cell("Target R*", b=1)] + [cell("w " + s, b=1) for s in kodeA] + [cell("Σw", b=1), cell("E(Rp)", b=1), cell("σp", b=1), cell("Status", b=1)],
                  [13, "1", cell(xp(MA["frontier"][0]["target"]), "=$C$5+(B13-1)*$C$8", "Target ke-k = Emin + (k − 1) × Δ. Tarik ke bawah sampai baris 37.")] +
                  [cell(xp(w, 1), k="Nilai tempel dari Input A C31:H31 setelah Solver (Paste Special > Values)." if j == 0 else None) for j, w in enumerate(MA["frontier"][0]["w"])] +
                  [cell("1", "=SUM(D13:I13)"), cell(xp(MA["frontier"][0]["erp"]), k="Nilai tempel dari Input A C33."), cell(xp(MA["frontier"][0]["sp"]), k="Nilai tempel dari Input A C35."),
                   cell("tidak efisien", '=IF(K13>=$K$38,"efisien","tidak efisien")', "Efisien kalau E(Rp) ≥ E(R) GMV di K38.")],
                  "gap",
                  [38, "GMV", "–"] + [cell(xp(w, 1)) for w in gA["w"]] + ["1", cell(xp(gA["erp"]), hl=1), cell(xp(gA["sp"]), hl=1), "batas"]]

babak3 = [
    {"id": "mw-1", "judul": "Bawaan dari CAPM dan APT, lalu input Set A",
     "meta": "Sheet Input A, parameter ditangkap sekali, vektor E(R) dan β ditarik ke kanan",
     "kenapa": f"""<p>Markowitz tidak menghitung ulang β atau status. Ia {mk('menerima kandidat dari CAPM dan APT')}. Set A berisi saham undervalued menurut CAPM
     (enam saham), Set B berisi saham undervalued menurut APT (lima saham, tanpa ASII). Tahap 1 sampai 5 dikerjakan terpisah untuk tiap set, lalu dibandingkan di evaluasi.
     Expected return memakai rata-rata aritmatik, sesuai Panduan Week 13.</p>""",
     "blok": T(
         tabel(["Bawaan", "Dari", "Nilai", "Untuk"], [
             ["Daftar Set A", "CAPM!C16:H16", ", ".join(d["setA"]), "Sheet Input A dan Frontier A"],
             ["Daftar Set B", "APT!J15:J20", ", ".join(d["setB"]), "Sheet Input B dan Frontier B"],
             ["β tiap saham", "CAPM!C11:H11", ", ".join(n(x, 2) for x in MA["beta"]), "βp, Treynor, Jensen"],
             ["Rf dan premi", "CAPM!C3, C5", p(C["Rf"]) + " dan " + p(C["premi"]), "Sharpe, Treynor, Jensen"]], judul="Bawaan dari babak sebelumnya", kiri=[2]),
         sheet("Input A", "BCDEFGH", input_param, cat="Saham dengan status Undervalued di CAPM yang masuk. Urutan saham di vektor E(R), β, bobot, dan Cov wajib sama."),
         jebak("Urutan emiten di vektor bobot, E(R), β, dan Cov tidak sama. Ini kesalahan yang disebut khusus di panduan.",
               "Jangan pakai GEOMEAN di sini. Markowitz pakai AVERAGE, GEOMEAN hanya untuk regresi kedua APT."),
     )},
    {"id": "mw-2", "judul": "Matriks kovarians populasi lewat ToolPak",
     "meta": "Covariance ToolPak hanya mengisi segitiga bawah, jadi dilengkapi dengan trik tiga blok",
     "kenapa": f"""<p>Risiko portofolio tidak cukup dihitung dari σ tiap saham. Yang menentukan adalah {mk('bagaimana saham bergerak bersama')}, yaitu kovarians.
     Data Analysis Covariance memakai pembagi n (populasi) dan hanya mengisi diagonal serta segitiga bawah. Padahal MMULT butuh matriks penuh, jadi segitiga atas dilengkapi.</p>""",
     "blok": T(
         {"t": "dialog", "judul": "Covariance", "path": "Data > Data Analysis > Covariance > OK", "baris": [
             {"l": "Input Range", "v": "Return!$C$3:$H$63", "a": "Return enam saham Set A beserta judul. Harus satu blok bersebelahan."},
             {"l": "Grouped By", "radio": ["Columns", "Rows"], "v": "Columns", "a": "Tiap saham satu kolom."},
             {"l": "Labels in First Row", "cek": True, "a": "Baris 3 berisi kode saham."},
             {"l": "Output Range", "v": "'Input A'!$B$13", "a": "Blok A mulai B13. Hasilnya 7 × 7 termasuk label."}]},
         sheet("Input A", "BCDEFGH", cov_blokA, judul="Blok A, output ToolPak (segitiga bawah)"),
         kartu("Melengkapi segitiga atas (Panduan Week 13 langkah 1.4)", """<ol>
           <li>Blok B13:H19, Copy, klik J13, <code>Paste Special > Transpose</code>. Ini blok B, isinya segitiga atas.</li>
           <li>Di C23 tulis <code>=IF(C14="",K14,C14)</code>, lalu tarik sampai H28. Ini blok C, matriks penuh yang disebut Cov.</li>
           <li>Cek simetris, misalnya D23 = C24, dan satu sel acak sama dengan <code>=COVARIANCE.P(Return!C4:C63,Return!D4:D63)</code>.</li></ol>"""),
         sheet("Input A", "BCDEFGH", cov_blokC, judul="Blok C, Cov penuh (diagonal = varians)", cat="Klik C23 untuk melihat logika IF."),
         jebak("STDEV.S dan COVARIANCE.S memakai pembagi n − 1. Panduan meminta populasi, jadi pakai ToolPak Covariance, STDEV.P, atau COVARIANCE.P.",
               "Matriks ToolPak yang belum dilengkapi membuat MMULT menganggap segitiga atas nol, σp jadi salah."),
         latihan(q("Varians BMRI ada di diagonal D24. σ BMRI = akar varians, berapa persen?", MA["sd"][1] * 100, f"√{n(covA[1][1], 6)} = {p(MA['sd'][1])}.", 0.01)),
     )},
    {"id": "mw-3", "judul": "Korelasi dan potensi diversifikasi",
     "meta": "Matriks korelasi tidak dipakai Solver, tapi dipakai untuk menjelaskan hasilnya",
     "kenapa": f"""<p>Korelasi adalah kovarians yang sudah distandardisasi ke rentang −1 sampai 1. Pasangan saham yang {mk('korelasinya rendah')} saling meredam,
     sehingga portofolio bisa punya risiko lebih kecil dari saham penyusunnya. Dua sampai tiga pasangan terendah dicatat, lalu dicek apakah mendapat bobot besar di GMV atau Sharpe maksimum.</p>""",
     "blok": T(
         {"t": "dialog", "judul": "Correlation", "path": "Data > Data Analysis > Correlation > OK", "baris": [
             {"l": "Input Range", "v": "Return!$C$3:$H$63"}, {"l": "Labels in First Row", "cek": True},
             {"l": "Output Range", "v": "'Input A'!$J$22", "a": "Di samping blok C. Lengkapi segitiga atas dengan trik yang sama, lalu Home > Conditional Formatting > Color Scales."}]},
         tabel([""] + kodeA, [[f"<b>{kodeA[i]}</b>"] + [n(korA[i][j], 2) for j in range(6)] for i in range(6)], judul="Matriks korelasi Set A"),
         tabel(["Pasangan", "ρ", "Arah gerak", "Potensi diversifikasi"], [
             ["BRMS–BBRI", n(korA[5][0], 3), "hampir tidak berhubungan", "sangat besar (ρ < 0)"],
             ["BRMS–BMRI", n(korA[5][1], 3), "hampir tidak berhubungan", "besar"],
             ["UNTR–BBNI", n(korA[4][2], 3), "hampir tidak berhubungan", "besar"],
             ["BBNI–BMRI", n(korA[2][1], 3), "searah kuat", "kecil"]], judul="Pasangan terendah dan tertinggi", sorot=[0]),
         catat("Tiga bank (BBRI, BMRI, BBNI) saling berkorelasi 0,67 sampai 0,78, jadi menggabungkan sesama bank sedikit menurunkan risiko. BRMS (tambang emas) dan UNTR (alat berat dan batu bara) hampir tidak berkorelasi dengan bank, merekalah sumber diversifikasi."),
         tabel(["Korelasi ρ", "Arah gerak", "Potensi diversifikasi"], [["ρ < 0", "berlawanan", "sangat besar"], ["0 ≤ ρ < 0,3", "hampir tidak berhubungan", "besar"], ["0,3 ≤ ρ < 0,7", "searah sedang", "sedang"], ["ρ ≥ 0,7", "searah kuat", "kecil"]], judul="Panduan baca (Panduan Week 13 langkah 1.7)"),
     )},
    {"id": "mw-4", "judul": "Model portofolio dengan bobot, E(Rp), dan σp",
     "meta": "Satu blok perhitungan yang dipakai ulang oleh semua run Solver",
     "kenapa": f"""<p>Blok model menghitung return dan risiko untuk bobot apa pun yang ditaruh di C31:H31. Solver nanti hanya {mk('mengubah sel bobot')}
     sambil melihat σp di C35. Coba geser slider di bawah untuk merasakan efek diversifikasi sebelum menyerahkan pencarian ke Solver.</p>""",
     "blok": T(
         rumus(r"E(R_p)=\sum_i w_iE(R_i)\qquad \sigma_p^2=\mathbf{w}\,\mathrm{Cov}\,\mathbf{w}'=\sum_i\sum_j w_iw_j\sigma_{ij}",
               [["w_i", "bobot saham i, total 1, tidak negatif"], [r"\sigma_{ij}", "kovarians saham i dan j dari blok C"]]),
         sheet("Input A", "BCDEFGHI", model, cat="Bobot 1/6 menghasilkan E(Rp) dan σp di atas. Angka di sheet berubah begitu Solver mengganti bobot."),
         {"t": "slider", "set": "A", "judul": "Geser bobot Set A, lihat posisinya terhadap frontier"},
         catat(f"Dengan bobot sama 1/6, E(Rp) = {p(MA['eq']['erp'])} dan σp = {p(MA['eq']['sp'])}. σp lebih kecil dari rata-rata σi ({p(float(np.mean(MA['sd'])))}). Selisihnya adalah manfaat diversifikasi."),
         jebak("MMULT di Excel lama tanpa Ctrl+Shift+Enter hanya mengeluarkan #VALUE! atau angka sel pertama.",
               "Bobot di baris dan TRANSPOSE di belakang. Kalau urutan perkalian dibalik, ukuran matriksnya tidak cocok."),
     )},
    {"id": "mw-5", "judul": "Portofolio varians minimum (GMV) dengan Solver",
     "meta": "Titik paling kiri kurva, pemisah bagian efisien dan tidak efisien",
     "kenapa": f"""<p>Solver dijalankan tanpa target return untuk mencari {mk('portofolio dengan risiko paling kecil')} yang mungkin dibentuk dari Set A.
     Hasilnya disebut GMV. Semua portofolio dengan E(Rp) di bawah E(R) GMV tidak efisien, karena selalu ada portofolio lain dengan risiko sama dan return lebih tinggi.</p>""",
     "blok": T(
         {"t": "teks", "html": "<p class=\"lbl\">Kalau menu Solver belum ada: <code>File > Options > Add-ins > Manage: Excel Add-ins > Go</code>, centang Solver Add-in.</p>"},
         solver(False), opsi,
         tabel(["Model optimasi", "Isi"], [["Fungsi tujuan", "Minimumkan σp (C35)"], ["Variabel keputusan", "w1 sampai w6 (C31:H31)"], ["Kendala", "Σw = 1, semua w ≥ 0"]], kiri=[1]),
         tabel(["Saham"] + kodeA + ["E(Rp)", "σp"], [["Bobot GMV"] + [p(w, 1) for w in gA["w"]] + [p(gA["erp"]), p(gA["sp"])]], judul="Hasil GMV Set A"),
         catat(f"GMV Set A memberi bobot terbesar ke ASII ({p(gA['w'][3], 1)}), saham dengan σ terkecil ({p(MA['sd'][3])}), dan bobot terkecil ke BRMS ({p(gA['w'][5], 1)}). E(R GMV) = {p(gA['erp'])}, σ GMV = {p(gA['sp'])}, lebih kecil dari σ saham mana pun."),
         jebak("Kalau hasil Solver berubah-ubah tiap dijalankan, reset bobot ke 1/6 lalu Solve ulang.",
               "Setelah Solve, pilih Keep Solver Solution, lalu catat bobot GMV ke Frontier A baris 38."),
     )},
    {"id": "mw-6", "judul": "Kurva frontier 25 titik",
     "meta": "Satu run Solver per target return, dari Emin sampai Emax",
     "kenapa": f"""<p>Frontier menjawab {mk('berapa risiko terkecil untuk tiap target return')}. Target dibuat 25 titik merata dari E(Ri) terkecil sampai terbesar. Untuk tiap target,
     isi C36 dengan target itu, Solver meminimumkan σp dengan kendala tambahan E(Rp) = R*, lalu bobot, E(Rp), dan σp ditempel sebagai nilai ke Frontier A.</p>""",
     "blok": T(
         rumus(r"\Delta=\frac{E_{max}-E_{min}}{K-1}=\frac{" + n(MA["emax"] * 100) + r"\%-" + n(MA["emin"] * 100) + r"\%}{24}=" + n(MA["delta"] * 100, 4) + r"\%\qquad R^*_k=E_{min}+(k-1)\Delta"),
         solver(True),
         tabel(["Langkah per target", "Yang dilakukan"], [
             ["a", "Ketik target ke-k dari Frontier A kolom C ke Input A C36 (boleh rujuk <code>='Frontier A'!C13</code> lalu ganti barisnya)"],
             ["b", "Data > Solver > Solve, Keep Solver Solution"],
             ["c", "Copy Input A C31:H31, Paste Special > Values ke baris k di Frontier A kolom D:I. Ulangi untuk C33 ke kolom K dan C35 ke kolom L"],
             ["d", "Bobot run sebelumnya biarkan sebagai titik awal run berikutnya supaya Solver cepat"]], kiri=[1]),
         sheet("Frontier A", "BCDEFGHIJKLM", frontier_sheet, cat="Baris 13 sampai 37 untuk 25 target, baris 38 untuk GMV."),
         tabel(fr_head, frA_rows, judul=f"Potongan tabel frontier Set A ({inef_A} tidak efisien, {MA['n_efisien']} efisien)", sorot=frA_sor),
         {"t": "grafik", "jenis": "frontier", "judul": "Frontier Set A dan Set B", "cat": "Garis putus-putus = bagian tidak efisien. Kedua kurva menyatu mulai titik 9 karena bobot ASII sudah nol di bagian atas."},
         kartu("Cek hasil (Panduan Week 13)", f"""<ul><li>Baris 1 = 100% BBRI (E(Ri) terkecil {p(MA['emin'])}), baris 25 = 100% BRMS (terbesar {p(MA['emax'])}).</li>
           <li>E(Rp) tiap baris sama dengan target R*.</li><li>σp turun sampai sekitar GMV lalu naik lagi, bentuk peluru. Tidak ada σp di bawah σ GMV {p(gA['sp'])}.</li></ul>"""),
         kartu("Klik-klikan grafik frontier", """<ol><li>Blok σp (kolom L) dan E(Rp) (kolom K) baris efisien, <code>Insert > Scatter with Smooth Lines</code>.</li>
           <li><code>Select Data > Add</code> seri tidak efisien (baris status tidak efisien plus GMV), lalu seri titik GMV dan titik tiap saham (σi; E(Ri)).</li>
           <li>Sumbu X = σp, sumbu Y = E(Rp). Bedakan warna dua bagian kurva.</li></ol>"""),
         jebak("Bila Solver gagal memenuhi kendala, kecilkan Constraint Precision di Options, atau ulangi run dengan bobot awal 1/N.",
               "Memilih portofolio rekomendasi dari bagian tidak efisien."),
     )},
    {"id": "mw-7", "judul": "Ulangi untuk Set B",
     "meta": "Lima saham undervalued APT, tanpa ASII",
     "kenapa": f"""<p>Langkah 3.1 sampai 3.6 diulang di sheet Input B dan Frontier B. Ada satu {mk('jalan pintas')} untuk kovarians. Karena kovarians berpasangan,
     matriks Set B sama persis dengan matriks Set A tanpa baris dan kolom ASII. ToolPak juga tidak bisa membaca kolom yang berloncatan (C:E lalu G:H), jadi cara ini lebih cepat.</p>""",
     "blok": T(
         tabel(["Cara", "Langkah"], [
             ["Jalan pintas", "Copy blok C Input A (B22:H28), Paste Special > Values ke Input B, lalu hapus baris dan kolom ASII"],
             ["Cara panduan", "Salin return 5 saham Set B ke blok bersebelahan di Input B, lalu jalankan ToolPak Covariance"]], kiri=[1]),
         kartu("Yang berubah di Input B", "<ul><li>Bobot C31:G31, total di H31, isi awal 1/5.</li><li>Cov 5 × 5, rumus σp² jadi <code>=MMULT(MMULT(C31:G31,C23:G27),TRANSPOSE(C31:G31))</code>.</li><li>Di Solver, By Changing $C$31:$G$31 dan kendala $H$31 = 1.</li></ul>"),
         tabel(["Saham"] + MB["kode"] + ["E(Rp)", "σp"], [["Bobot GMV"] + [p(w, 1) for w in gB["w"]] + [p(gB["erp"]), p(gB["sp"])]], judul="Hasil GMV Set B"),
         tabel(frB_head, frB_rows, judul=f"Potongan tabel frontier Set B ({inef_B} tidak efisien, {MB['n_efisien']} efisien)", sorot=frB_sor),
         catat(f"Tanpa ASII, risiko minimum naik dari {p(gA['sp'])} ke {p(gB['sp'])}, karena ASII adalah saham paling tenang yang di GMV Set A mendapat bobot {p(gA['w'][3], 1)}. Mulai titik 9 kedua frontier identik, karena di sana bobot ASII sudah nol."),
         latihan(q("Berapa portofolio efisien di Set B (dari 25 titik)?", MB["n_efisien"], f"{MB['n_efisien']} titik efisien, {inef_B} tidak efisien.", 0.1, "")),
     )},
]

# =====================================================================
# BABAK 4 EVALUASI
# =====================================================================
def ev_row(label, r):
    return [label, p(r["erp"]), p(r["sp"]), n(r["bp"]), n(r["sharpe"]), p(r["treynor"]), p(r["jensen"])]


ev_head = ["Portofolio", "E(Rp)", "σp", "βp", "Sharpe", "Treynor", "Jensen α"]
r25A = MA["frontier"][24]; r1A = MA["frontier"][0]
ringkas = [ev_row("GMV Set A (CAPM)", gA), ev_row(f"Sharpe maks Set A (titik {MA['best']['sharpe']})", bestA),
           ev_row("GMV Set B (APT)", gB), ev_row(f"Sharpe maks Set B (titik {MB['best']['sharpe']})", bestB),
           ["Indeks acuan IHSG", p(BE["erp"]), p(BE["sp"]), "1", n(BE["sharpe"]), p(BE["treynor"]), "0"]]
ev_sheet = [[12, cell("No", b=1), cell("E(Rp)", b=1), "…", cell("βp", b=1), cell("Sharpe", b=1), cell("Treynor", b=1), cell("Jensen α", b=1)]]
for r in [MA["frontier"][i] for i in (0, 8, 12, 24)]:
    rr = 12 + r["no"]
    ev_sheet.append([rr, str(r["no"]), xp(r["erp"]), "",
                     cell(xn(r["bp"]), f"=SUMPRODUCT(D{rr}:I{rr},$D$10:$I$10)", "βp = Σ wi βi. β dari CAPM sudah ditangkap di baris 10." if r["no"] == 1 else None),
                     cell(xn(r["sharpe"]), f"=(K{rr}-$C$3)/L{rr}", "(E(Rp) − Rf) / σp." if r["no"] == 1 else None, hl=(r["no"] == MA["best"]["sharpe"])),
                     cell(xp(r["treynor"]), f"=(K{rr}-$C$3)/N{rr}", "(E(Rp) − Rf) / βp. Hanya bermakna kalau βp > 0." if r["no"] == 1 else None),
                     cell(xp(r["jensen"]), f"=K{rr}-($C$3+N{rr}*$C$4)", "E(Rp) − [Rf + βp × premi]." if r["no"] == 1 else None)])
ev_sheet += ["gap", [40, cell("Sharpe maks", b=1), cell(xn(bestA["sharpe"]), "=MAX(O13:O38)"), cell(str(MA["best"]["sharpe"]), "=INDEX(B13:B38,MATCH(C40,O13:O38,0))", "Mencari nomor portofolio yang Sharpe-nya terbesar.")]]

babak4 = [
    {"id": "ev-1", "judul": "Tiga ukuran kinerja",
     "meta": "Kolom tambahan N sampai Q di tabel frontier, untuk semua baris termasuk GMV",
     "kenapa": f"""<p>Evaluasi kinerja ibarat {mk('rapor dari tiga guru')}. Sharpe menilai imbalan per satuan risiko total (σ). Treynor menilai imbalan per satuan risiko pasar (β).
     Jensen menilai selisih return dari yang dituntut CAPM. Ketiganya memakai Rf dan premi dari CAPM, dan βp dari β CAPM tiap saham, jadi rantai dari babak 1 dipakai penuh di sini.</p>""",
     "blok": T(
         rumus(r"S_p=\frac{R_p-R_f}{\sigma_p}\qquad T_p=\frac{R_p-R_f}{\beta_p}\qquad \alpha_p=R_p-[R_f+\beta_p(R_m-R_f)]\qquad \beta_p=\sum_i w_i\beta_i"),
         rumus(r"\begin{aligned}\beta_p&=" + "+".join(f"({n(w, 3)})({n(b, 3)})" for w, b in zip(bestA["w"], MA["beta"]) if w > 1e-4) + "=" + n(bestA["bp"]) +
               r"\\ S_p&=\frac{" + n(bestA["erp"] * 100) + r"\%-" + n(C["Rf"] * 100) + r"\%}{" + n(bestA["sp"] * 100) + r"\%}=" + n(bestA["sharpe"]) +
               r"\\ T_p&=\frac{" + n(bestA["erp"] * 100) + r"\%-" + n(C["Rf"] * 100) + r"\%}{" + n(bestA["bp"]) + r"}=" + n(bestA["treynor"] * 100) +
               r"\%\\ \alpha_p&=" + n(bestA["erp"] * 100) + r"\%-[" + n(C["Rf"] * 100) + r"\%+" + n(bestA["bp"]) + r"(" + n(C["premi"] * 100) + r"\%)]=" + n(bestA["jensen"] * 100) + r"\%\end{aligned}",
               judul=f"Contoh titik {MA['best']['sharpe']} Set A (Sharpe tertinggi)"),
         sheet("Frontier A", "BKMNOPQ" if False else "BCDEFGH", [[3, "Rf", cell(xp(C["Rf"]), "='Input A'!C3", hl=1)], [4, "Premi", cell(xp(C["premi"]), "='Input A'!C5", hl=1)],
                                                                 [10, cell("β", b=1), "", cell(xn(MA["beta"][0]), "='Input A'!C9", "β tiap saham ditangkap sekali di baris 10, tarik ke kanan D10:I10."), xn(MA["beta"][1]), xn(MA["beta"][2]), xn(MA["beta"][3]), xn(MA["beta"][4])]],
               judul="Blok bantu di Frontier A", cat="β BRMS ada di I10. Baris 10 ini yang dirujuk SUMPRODUCT βp."),
         {"t": "sheet", "tabs": TABS, "aktif": "Frontier A", "kol": ["B", "K", "…", "N", "O", "P", "Q"], "baris": ev_sheet, "cat": "Kolom N sampai Q ditambahkan di kanan tabel frontier, tarik ke bawah sampai baris 38 (GMV)."},
         tabel(["Ukuran", "Kalau tinggi berarti", "Pembagi"], [["Sharpe", "Imbalan besar untuk tiap satuan risiko total", "σp"], ["Treynor", "Imbalan besar untuk tiap satuan risiko pasar", "βp"], ["Jensen α", "Return di atas yang dituntut CAPM", "tidak ada"]], kiri=[1]),
         latihan(q(f"GMV Set A punya E(Rp) {p(gA['erp'])} dan σp {p(gA['sp'])}. Sharpe-nya berapa? (Rf {p(C['Rf'])})", gA["sharpe"], f"({p(gA['erp'])} − {p(C['Rf'])}) / {p(gA['sp'])} = {n(gA['sharpe'])}.", 0.003, "")),
     )},
    {"id": "ev-2", "judul": "Peringkat yang tidak sama",
     "meta": "Kenapa Sharpe memilih titik tengah, Treynor dan Jensen memilih 100% BRMS",
     "kenapa": f"""<p>Di Set A, Sharpe tertinggi ada di titik {MA['best']['sharpe']}, sedangkan Treynor dan Jensen tertinggi di titik 25 (100% BRMS). Perbedaan ini muncul karena
     {mk('pembaginya berbeda')}. Titik 25 punya σ paling besar sehingga Sharpe-nya turun, tapi β-nya hanya {n(r25A['bp'])}, jadi per satuan risiko pasar terlihat sangat bagus.
     Premi negatif memperparah keadaan, karena makin besar β, makin kecil return yang dituntut CAPM, sehingga Jensen α membesar.</p>""",
     "blok": T(
         tabel(["Titik", "E(Rp)", "σp", "βp", "Sharpe", "Treynor", "Jensen α"],
               [[str(r["no"]) if r["no"] != "GMV" else "GMV"] + ev_row("", r)[1:] for r in [r1A, gA, bestA, r25A]], judul="Set A, empat titik penting", sorot=[2]),
         catat(f"Sharpe tertinggi di titik {MA['best']['sharpe']} ({n(bestA['sharpe'])}), Treynor dan Jensen tertinggi di titik 25. Bila peringkat berbeda, investor yang hanya memegang portofolio ini (tidak terdiversifikasi lagi) memakai Sharpe karena seluruh risikonya ditanggung. Investor yang portofolionya bagian dari portofolio besar memakai Treynor atau Jensen karena risiko unik hilang lewat diversifikasi."),
         jebak("Treynor hanya bermakna kalau βp > 0. Di data ini semua βp positif.",
               "Titik 13 dan 14 punya Sharpe hampir sama (0,258). Portofolio singgung sebenarnya ada di antara keduanya, laporkan titik dengan Sharpe tertinggi dari tabel."),
     )},
    {"id": "ev-3", "judul": "Banding Set A, Set B, dan IHSG",
     "meta": "Tabel ringkasan Panduan Week 13 langkah 6.2",
     "kenapa": f"""<p>Dua set dibandingkan lewat portofolio kuncinya, yaitu GMV dan Sharpe tertinggi, lalu dibandingkan dengan {mk('IHSG sebagai indeks acuan')}. Untuk IHSG,
     σm = simpangan baku populasi return IHSG (Return!I67), β = 1, dan α = 0.</p>""",
     "blok": T(
         tabel(ev_head, ringkas, judul="Ringkasan evaluasi, per bulan", sorot=[1, 3]),
         {"t": "grafik", "jenis": "frontier", "judul": "Frontier gabungan dengan GMV, Sharpe maksimum, dan IHSG"},
         tabel(["Pertanyaan panduan", "Jawaban"], [
             ["Berapa portofolio efisien?", f"Set A {MA['n_efisien']} dari 25, Set B {MB['n_efisien']} dari 25. Portofolio efisien punya Sharpe lebih tinggi dari yang tidak efisien pada risiko yang sama."],
             ["Frontier mana lebih ke kiri atas?", "Set A di bagian bawah, karena ASII (σ terkecil) ikut menurunkan risiko minimum. Di bagian atas keduanya sama karena bobot ASII nol."],
             ["Pasangan korelasi rendah dapat bobot besar?", f"Ya. Portofolio Sharpe tertinggi berisi BMRI {p(bestA['w'][1], 1)}, BRMS {p(bestA['w'][5], 1)}, UNTR {p(bestA['w'][4], 1)}. BRMS–BMRI adalah pasangan berkorelasi rendah (ρ {n(korA[5][1], 2)})."],
             ["Mengungguli IHSG?", f"Ya di ketiga ukuran. Sharpe IHSG {n(BE['sharpe'])} dan Treynor {p(BE['treynor'])} negatif karena IHSG kalah dari Rf."],
             ["Peringkat sama?", "Tidak, lihat langkah 4.2. Sharpe memakai risiko total, Treynor dan Jensen memakai risiko sistematis."]], kiri=[0, 1]),
     )},
    {"id": "ev-4", "judul": "Rekomendasi dan kalimat jawaban",
     "meta": "Menutup pertanyaan besar dari halaman peta",
     "kenapa": f"""<p>Pertanyaan pembuka sudah bisa dijawab dengan angka. Saham yang layak dibeli adalah lima saham undervalued di kedua model (BBRI, BMRI, BBNI, UNTR, BRMS),
     ditambah ASII bila mengikuti CAPM saja. Porsinya {mk('bergantung profil investor')}.</p>""",
     "blok": T(
         tabel(["Profil investor", "Portofolio", "Bobot", "E(Rp)", "σp"], [
             ["Konservatif, ingin risiko terkecil", "GMV Set A", ", ".join(f"{s} {p(w, 1)}" for s, w in zip(kodeA, gA["w"])), p(gA["erp"]), p(gA["sp"])],
             ["Moderat sampai agresif, ingin imbalan per risiko terbaik", f"Sharpe tertinggi (titik {MA['best']['sharpe']})", ", ".join(f"{s} {p(w, 1)}" for s, w in zip(kodeA, bestA["w"]) if w > 1e-3), p(bestA["erp"]), p(bestA["sp"])]], kiri=[0, 2]),
         {"t": "kartu", "judul": "Kalimat jawaban siap tulis", "kelas": "catat", "html": f"""<p>Portofolio yang direkomendasikan adalah portofolio Sharpe tertinggi pada titik {MA['best']['sharpe']}, yang identik di Set A dan Set B karena bobot ASII nol.
           Komposisinya BMRI {p(bestA['w'][1], 1)}, BRMS {p(bestA['w'][5], 1)}, dan UNTR {p(bestA['w'][4], 1)}, dengan E(Rp) {p(bestA['erp'])} dan σp {p(bestA['sp'])} per bulan.
           Sharpe ratio {n(bestA['sharpe'])} adalah yang tertinggi di antara seluruh portofolio efisien dan jauh di atas IHSG ({n(BE['sharpe'])}). Portofolio ini cocok untuk investor moderat sampai agresif.
           Investor konservatif lebih cocok memakai GMV Set A dengan σp {p(gA['sp'])}.</p>"""},
         kartu("Catatan kritis", f"""<ul><li>Sharpe tahunan titik {MA['best']['sharpe']} ≈ {n(bestA['sharpe'] * 12 ** 0.5, 2)} (dikali √12), masih di bawah 1.</li>
           <li>BRMS mendapat bobot besar karena return historisnya sangat tinggi (5,05% per bulan) pada periode ini. Return masa lalu belum tentu berulang.</li>
           <li>Premi pasar negatif membuat Jensen α dan status CAPM terlihat terlalu bagus untuk semua saham.</li></ul>"""),
     )},
    {"id": "kilat", "judul": "Jalur kilat kuis",
     "meta": "Urutan minimal di SEB, dari data mentah sampai rekomendasi",
     "kenapa": "<p>Halaman ini merangkum urutan kerja tanpa penjelasan panjang. Kalau waktu tinggal sedikit, kerjakan baris yang ditandai wajib dulu.</p>",
     "blok": T(
         tabel(["No", "Sheet", "Yang dikerjakan", "Rumus atau menu kunci"], [
             ["1", "Data", "Tempel harga, BI-Rate, faktor mulai B2", "Satu bulan sebelum return pertama"],
             ["2", "Return", "Return, Rf, F1 sampai F3, rekap baris 65 sampai 67", "<code>=(Data!C4-Data!C3)/Data!C3</code>, <code>=Data!J4/100/12</code>, <code>AVERAGE</code>, <code>GEOMEAN(1+...)-1</code>, <code>STDEV.P</code>"],
             ["3", "CAPM", "Parameter, β, R², E(R) CAPM, α, status", "<code>SLOPE(saham,$IHSG$)</code>, <code>=$C$3+C11*$C$5</code>"],
             ["4", "CAPM", "Uji t β", "<code>INDEX(LINEST(...),2,1)</code>, <code>T.INV.2T</code>, <code>T.DIST.2T</code>"],
             ["5", "Reg1", "Regresi pertama per saham, output tiap 10 kolom", "Data Analysis > Regression, X = K3:M63"],
             ["6", "APT", "Tabel E(R) geo dan b, regresi kedua, λ ke parameter", "Regression Y = C14:C20, X = D14:F20"],
             ["7", "APT", "E(R) APT, α, status, cek Σα = 0", "<code>=$C$3+D15*$C$4+E15*$C$5+F15*$C$6</code>"],
             ["8", "Input A", "E(R), β, Cov populasi penuh, σi, model", "ToolPak Covariance, <code>=IF(C14=\"\",K14,C14)</code>, <code>SUMPRODUCT</code>, <code>MMULT</code>"],
             ["9", "Input A", "GMV", "Solver Min C35, ubah C31:H31, Σw = 1, w ≥ 0, GRG Nonlinear"],
             ["10", "Frontier A", "25 target, Solver per target, tempel nilai, status", "<code>=$C$5+(B13-1)*$C$8</code>, kendala C33 = C36"],
             ["11", "Frontier A", "βp, Sharpe, Treynor, Jensen", "<code>SUMPRODUCT(w,$β$)</code>, <code>(K-Rf)/L</code>"],
             ["12", "Input B, Frontier B", "Ulang untuk Set B", "Cov B = Cov A tanpa baris dan kolom ASII"],
             ["13", "Evaluasi", "Tabel ringkas, banding IHSG, rekomendasi", "σm = <code>STDEV.P</code> return IHSG"]], kiri=[2, 3]),
         tabel(["Angka kunci", "Nilai"], [["Rf, E(Rm), premi", f"{p(C['Rf'])}, {p(C['ERm'])}, {p(C['premi'])}"], ["t tabel CAPM (df 58)", n(C["t_tab"])],
                                         ["F tabel reg1 (3; 56), reg2 (3; 2)", f"{n(A['F_tab1'])}, {n(A['F_tab2'])}"], ["λ0 sampai λ3", ", ".join(p(x) for x in r2["b"])],
                                         ["GMV A, GMV B", f"σ {p(gA['sp'])} dan {p(gB['sp'])}"], ["Sharpe maks", f"titik {MA['best']['sharpe']}, {n(bestA['sharpe'])}"]], judul="Angka yang bisa dipakai buat cek cepat", kiri=[0]),
         kartu("Kesalahan yang paling sering", """<ul><li>Mencampur satuan, misalnya Rf tahunan dengan return bulanan.</li><li>SLOPE terbalik, atau kolom IHSG tidak dikunci $.</li>
           <li>Memakai STDEV.S atau COVARIANCE.S, padahal panduan minta populasi.</li><li>Cov ToolPak belum dilengkapi segitiga atasnya.</li>
           <li>Urutan saham di w, E(R), β, Cov tidak sama.</li><li>Merekomendasikan portofolio dari bagian tidak efisien.</li></ul>""", "jebak"),
     )},
]

KONTEN = {
    "kode": "mip-kuis2",
    "babak": [
        {"judul": "Mulai di sini", "nomor": "", "langkah": peta},
        {"judul": "Babak 1 · CAPM", "nomor": "1", "langkah": babak1},
        {"judul": "Babak 2 · APT", "nomor": "2", "langkah": babak2},
        {"judul": "Babak 3 · Markowitz", "nomor": "3", "langkah": babak3},
        {"judul": "Babak 4 · Evaluasi", "nomor": "4", "langkah": babak4},
    ],
    "data": {
        "saham": S, "capm": {"Rf": C["Rf"], "ERm": C["ERm"], "premi": C["premi"], "saham": {s: {k: cs[s][k] for k in ("beta", "er_hist", "er_capm", "alpha")} for s in S}},
        "apt": {"saham": {s: aps[s] for s in S}},
        "mwA": {k: MA[k] for k in ("kode", "mu", "sd", "cov", "beta", "gmv", "frontier", "best", "eq")},
        "mwB": {k: MB[k] for k in ("kode", "mu", "sd", "cov", "beta", "gmv", "frontier", "best", "eq")},
        "bench": BE,
    },
}
# kilat jadi babak tersendiri tanpa nomor
KONTEN["babak"][4]["langkah"] = babak4[:-1]
KONTEN["babak"].append({"judul": "Penutup", "nomor": "", "langkah": [babak4[-1]]})

js = "window.KONTEN = " + json.dumps(KONTEN, ensure_ascii=False, default=float) + ";\n"
open("web/konten.js", "w").write(js)
print("konten.js", len(js) // 1024, "KB,", sum(len(b["langkah"]) for b in KONTEN["babak"]), "langkah")
