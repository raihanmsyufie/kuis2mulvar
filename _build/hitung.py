"""Hitung ulang semua angka Kuis 2 MIP (CAPM, APT, Markowitz, evaluasi) mengikuti panduan dosen 2026."""
import json
import numpy as np
import pandas as pd
from scipy import stats, optimize

df = pd.read_csv("data.csv", parse_dates=["Date"])
SAHAM = ["BBRI", "BMRI", "BBNI", "ASII", "UNTR", "BRMS"]
H = df[SAHAM + ["IHSG"]]
R = (H / H.shift(1) - 1).iloc[1:].reset_index(drop=True)          # 60 return bulanan
bulan = df["Date"].dt.strftime("%Y-%m").tolist()
rf_bln = (df["BIRATE"] / 100 / 12).iloc[1:].reset_index(drop=True)  # Panduan CAPM: (C2/100)/12, sejajar bulan return
n = len(R)


def ols(y, X):
    X1 = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(X1, y, rcond=None)
    e = y - X1 @ b
    k = X1.shape[1]
    df_res = len(y) - k
    s2 = e @ e / df_res
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X1.T @ X1)))
    t = b / se
    p = 2 * stats.t.sf(np.abs(t), df_res)
    sst = ((y - y.mean()) ** 2).sum()
    sse = e @ e
    r2 = 1 - sse / sst
    ssr = sst - sse
    F = (ssr / (k - 1)) / (sse / df_res)
    pF = stats.f.sf(F, k - 1, df_res)
    return dict(b=b.tolist(), se=se.tolist(), t=t.tolist(), p=p.tolist(), r2=r2, F=F, pF=pF,
                df_res=df_res, df_reg=k - 1, sse=sse, ssr=ssr, sst=sst, s=np.sqrt(s2), e=e.tolist(),
                r2adj=1 - (1 - r2) * (len(y) - 1) / df_res)


# ---------------- CAPM ----------------
Rf = rf_bln.mean()
ERm = R["IHSG"].mean()
premi = ERm - Rf
capm = {}
for s in SAHAM:
    o = ols(R[s].values, R["IHSG"].values)
    beta = o["b"][1]
    er_hist = R[s].mean()
    er_capm = Rf + beta * premi
    capm[s] = dict(beta=beta, intercept=o["b"][0], se_beta=o["se"][1], t_beta=o["t"][1], p_beta=o["p"][1],
                   r2=o["r2"], er_hist=er_hist, er_capm=er_capm, alpha=er_hist - er_capm,
                   status="Undervalued" if er_hist - er_capm > 0 else "Overvalued",
                   df=o["df_res"], s=o["s"], F=o["F"], pF=o["pF"], se_int=o["se"][0], t_int=o["t"][0],
                   p_int=o["p"][0])
t_tab_capm = stats.t.ppf(0.975, n - 2)

# ---------------- APT ----------------
F = pd.DataFrame({
    "F1 kurs": (df["KURS"] / df["KURS"].shift(1) - 1).iloc[1:].values,
    "F2 emas": (df["EMAS"] / df["EMAS"].shift(1) - 1).iloc[1:].values,
    "F3 inflasi": ((df["INFLASI"] - df["INFLASI"].shift(1)) / 100).iloc[1:].values,
})
korF = F.corr().values.tolist()
reg1 = {}
for s in SAHAM:
    o = ols(R[s].values, F.values)
    reg1[s] = dict(a=o["b"][0], b=o["b"][1:], se=o["se"], t=o["t"], p=o["p"], r2=o["r2"], F=o["F"], pF=o["pF"],
                   df_res=o["df_res"], s=o["s"], r2adj=o["r2adj"], ssr=o["ssr"], sse=o["sse"])
geo = {s: float(np.exp(np.log(1 + R[s]).mean()) - 1) for s in SAHAM}
Y2 = np.array([geo[s] for s in SAHAM])
X2 = np.array([reg1[s]["b"] for s in SAHAM])
o2 = ols(Y2, X2)
lam = o2["b"]
apt = {}
for i, s in enumerate(SAHAM):
    er_apt = lam[0] + X2[i] @ np.array(lam[1:])
    a = geo[s] - er_apt
    apt[s] = dict(er_geo=geo[s], er_apt=float(er_apt), alpha=float(a),
                  status="Undervalued" if a > 0 else "Overvalued")
sum_alpha = sum(apt[s]["alpha"] for s in SAHAM)
t_tab_reg1 = stats.t.ppf(0.975, n - 4)
F_tab_reg1 = stats.f.ppf(0.95, 3, n - 4)
t_tab_reg2 = stats.t.ppf(0.975, o2["df_res"])
F_tab_reg2 = stats.f.ppf(0.95, 3, o2["df_res"])


# ---------------- Markowitz ----------------
def markowitz(kode):
    X = R[kode].values
    mu = X.mean(axis=0)
    cov = np.cov(X, rowvar=False, ddof=0)            # populasi, sama dengan ToolPak Covariance
    kor = np.corrcoef(X, rowvar=False)
    sd = np.sqrt(np.diag(cov))
    N = len(kode)
    beta = np.array([capm[s]["beta"] for s in kode])
    cons = [{"type": "eq", "fun": lambda w: w.sum() - 1}]
    bnds = [(0, 1)] * N

    def solve(target=None, w0=None):
        c = list(cons)
        if target is not None:
            c.append({"type": "eq", "fun": lambda w, t=target: w @ mu - t})
        w0 = np.full(N, 1 / N) if w0 is None else w0
        r = optimize.minimize(lambda w: np.sqrt(w @ cov @ w), w0, method="SLSQP", bounds=bnds, constraints=c,
                              options={"ftol": 1e-14, "maxiter": 1000})
        w = np.clip(r.x, 0, None)
        w = w / w.sum()
        return w

    def row(w, label, target=None):
        erp = float(w @ mu)
        sp = float(np.sqrt(w @ cov @ w))
        bp = float(w @ beta)
        return dict(no=label, target=target, w=w.tolist(), erp=erp, sp=sp, bp=bp,
                    sharpe=(erp - Rf) / sp, treynor=(erp - Rf) / bp, jensen=erp - (Rf + bp * premi))

    wg = solve()
    gmv = row(wg, "GMV")
    emin, emax = mu.min(), mu.max()
    K = 25
    d = (emax - emin) / (K - 1)
    rows, w0 = [], None
    for k in range(K):
        tgt = emin + k * d
        w = solve(tgt, w0)
        # ulang dari 1/N kalau hasilnya lebih kecil dari GMV (cek panduan)
        rr = row(w, k + 1, tgt)
        if rr["sp"] < gmv["sp"] - 1e-9:
            w = solve(tgt)
            rr = row(w, k + 1, tgt)
        rr["status"] = "efisien" if rr["erp"] >= gmv["erp"] - 1e-12 else "tidak efisien"
        rows.append(rr)
        w0 = w
    gmv["status"] = "batas"
    w_eq = np.full(N, 1 / N)
    eq = row(w_eq, "1/N")
    allr = rows + [gmv]
    best = {m: max(allr, key=lambda r: r[m] if (m != "treynor" or r["bp"] > 0) else -9)["no"]
            for m in ["sharpe", "treynor", "jensen"]}
    return dict(kode=kode, mu=mu.tolist(), sd=sd.tolist(), cov=cov.tolist(), kor=kor.tolist(), beta=beta.tolist(),
                emin=float(emin), emax=float(emax), delta=float(d), gmv=gmv, frontier=rows, eq=eq, best=best,
                n_efisien=sum(r["status"] == "efisien" for r in rows))


setA = [s for s in SAHAM if capm[s]["status"] == "Undervalued"]
setB = [s for s in SAHAM if apt[s]["status"] == "Undervalued"]
mwA = markowitz(setA)
mwB = markowitz(setB)
sm = float(R["IHSG"].std(ddof=0))
bench = dict(erp=ERm, sp=sm, bp=1.0, sharpe=(ERm - Rf) / sm, treynor=ERm - Rf, jensen=0.0)

out = dict(
    n=n, bulan=bulan, saham=SAHAM,
    harga={c: df[c].round(4).tolist() for c in SAHAM + ["IHSG", "KURS", "EMAS", "INFLASI", "BIRATE"]},
    ret={c: R[c].tolist() for c in SAHAM + ["IHSG"]}, rf_bln=rf_bln.tolist(),
    faktor={c: F[c].tolist() for c in F.columns},
    capm=dict(Rf=Rf, ERm=ERm, premi=premi, saham=capm, t_tab=t_tab_capm, df=n - 2),
    apt=dict(reg1=reg1, korF=korF, geo=geo, reg2=dict(b=lam, se=o2["se"], t=o2["t"], p=o2["p"], r2=o2["r2"],
             F=o2["F"], pF=o2["pF"], df_res=o2["df_res"], r2adj=o2["r2adj"], ssr=o2["ssr"], sse=o2["sse"],
             s=o2["s"]), saham=apt, sum_alpha=sum_alpha, t_tab1=t_tab_reg1, F_tab1=F_tab_reg1,
             t_tab2=t_tab_reg2, F_tab2=F_tab_reg2, meanF=F.mean().tolist()),
    setA=setA, setB=setB, mwA=mwA, mwB=mwB, bench=bench,
)
json.dump(out, open("hasil.json", "w"), indent=1, default=float)

pct = lambda x: f"{x*100:.3f}%"
print("Rf", pct(Rf), "E(Rm)", pct(ERm), "premi", pct(premi), "t_tab", round(t_tab_capm, 3))
for s in SAHAM:
    c = capm[s]
    print(s, "b=%.3f se=%.3f t=%.3f p=%.4f R2=%.3f" % (c["beta"], c["se_beta"], c["t_beta"], c["p_beta"], c["r2"]),
          "Eh", pct(c["er_hist"]), "Ec", pct(c["er_capm"]), "a", pct(c["alpha"]), c["status"])
print("korF", np.round(korF, 3))
for s in SAHAM:
    r = reg1[s]
    print(s, "a=%.4f b=" % r["a"], np.round(r["b"], 3), "p", np.round(r["p"], 3), "R2=%.3f F=%.3f pF=%.4f" % (r["r2"], r["F"], r["pF"]))
print("lam", np.round(lam, 5), "se", np.round(o2["se"], 5), "p", np.round(o2["p"], 3), "R2", round(o2["r2"], 3), "F", round(o2["F"], 3), "pF", round(o2["pF"], 3))
for s in SAHAM:
    print(s, "geo", pct(geo[s]), "apt", pct(apt[s]["er_apt"]), "a", pct(apt[s]["alpha"]), apt[s]["status"])
print("sum alpha", sum_alpha, "t2", t_tab_reg2, "F2", F_tab_reg2, "t1", t_tab_reg1, "F1", F_tab_reg1)
for nm, mw in [("A", mwA), ("B", mwB)]:
    print("SET", nm, mw["kode"], "mu", [pct(x) for x in mw["mu"]], "sd", [pct(x) for x in mw["sd"]])
    g = mw["gmv"]
    print(" GMV", np.round(g["w"], 4), pct(g["erp"]), pct(g["sp"]), "Sh %.3f" % g["sharpe"])
    for r in mw["frontier"]:
        print("  %2d" % r["no"], pct(r["target"]), np.round(r["w"], 3), pct(r["erp"]), pct(r["sp"]), r["status"],
              "bp %.3f Sh %.3f Tr %s J %s" % (r["bp"], r["sharpe"], pct(r["treynor"]), pct(r["jensen"])))
    print(" best", mw["best"], "n_eff", mw["n_efisien"], "eq", pct(mw["eq"]["erp"]), pct(mw["eq"]["sp"]))
print("bench", {k: round(v, 5) for k, v in bench.items()})
