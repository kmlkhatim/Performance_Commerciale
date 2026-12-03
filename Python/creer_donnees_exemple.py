#!/usr/bin/env python3
"""Génère des données FICTIVES de performance commerciale (2025-01-01 -> 2026-11-26) dans ../Donnees :
Ventes.xlsx, Devis.xlsx, Objectifs.xlsx, Clients.xlsx. Remplacez-les par vos exports CRM/ERP (mêmes colonnes)."""
from pathlib import Path
import numpy as np, pandas as pd

OUT = Path(__file__).resolve().parent.parent / "Donnees"; OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(42)
D0, D1 = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-11-26")
COM = [("Youssef Alaoui", "Équipe Nord", ["Tétouan-Martil", "Tanger"], 1.15, 1.10), ("Salma Benjelloun", "Équipe Nord", ["Tanger", "Tétouan-Martil"], 1.00, 1.00),
       ("Karim El Idrissi", "Équipe Centre", ["Casablanca"], 1.20, 1.25), ("Imane Tazi", "Équipe Centre", ["Casablanca", "Rabat"], 0.95, 0.85),
       ("Omar Berrada", "Équipe Centre", ["Rabat", "Fès"], 0.85, 0.75), ("Hajar Lahlou", "Équipe Nord", ["Fès", "Tanger"], 1.05, 1.05)]
FAM = {"Équipement": (9000, .30), "Consommables": (1800, .38), "Services": (4500, .55), "Maintenance": (3000, .45)}
ZONES = sorted({z for c in COM for z in c[2]})
span = (D1 - D0).days
vent, devis, cli = [], [], []
oid = did = 0
def jitter(x, s): return float(x * rng.lognormal(0, s))
for i in range(430):
    b2b = i < 160; com = COM[rng.integers(len(COM))]; zone = com[2][0] if rng.random() < .7 else com[2][-1]
    start = D0 + pd.Timedelta(days=int(rng.integers(-700, span - 60)))
    end = D1 if rng.random() > (.22 if b2b else .35) else start + pd.Timedelta(days=int(rng.integers(120, 600)))
    gap = rng.uniform(35, 110) if b2b else rng.uniform(55, 150)
    t = max(start, D0 + pd.Timedelta(days=int(rng.integers(0, 40))))
    cid = f"C{i + 1:04d}"; cli.append((cid, f"{'Société' if b2b else 'Client'} {cid[1:]}", "B2B" if b2b else "Particulier/TPE", zone, com[0]))
    while t < min(end, D1):
        f = rng.choice(list(FAM), p=[.30, .30, .22, .18] if b2b else [.15, .60, .10, .15]); base, mg = FAM[f]
        ca = round(jitter(base * (1.0 if b2b else .22), .45) * (1 + .0006 * (t - D0).days) * (com[3] ** .5), 2)
        canal = "Prospection" if b2b else ("Boutique" if rng.random() < .6 else "Site web"); dv = None
        if canal == "Prospection":
            did += 1; dv = f"D{did:05d}"; cyc = int(np.clip(rng.normal(28 / com[4] ** .4, 9), 5, 90)); contact = t - pd.Timedelta(days=cyc)
            devis.append((dv, cid, com[0], com[1], zone, f, canal, contact, contact + pd.Timedelta(days=int(rng.integers(2, 8))), t, ca, "Gagné", "Gagné"))
        oid += 1; vent.append((f"V{oid:05d}", t, cid, com[0], com[1], zone, f, canal, ca, round(ca * (1 - np.clip(rng.normal(mg, .05), .1, .8)), 2), dv))
        t += pd.Timedelta(days=max(7, int(rng.normal(gap, gap * .3))))
# devis perdus (≈ conversion 25-40 %) et en cours
won = pd.DataFrame(devis, columns="Devis_ID Client_ID Commercial Equipe Zone Famille Canal Date_Contact Date_Devis Date_Signature Montant Statut Etape".split())
for _, w in won.iterrows():
    c = next(x for x in COM if x[0] == w.Commercial)
    for _ in range(rng.poisson(1.9 / c[4] ** .7)):
        did += 1; contact = w.Date_Contact + pd.Timedelta(days=int(rng.integers(-120, 120)))
        if contact < D0 or contact > D1 - pd.Timedelta(days=45): continue
        devis.append((f"D{did:05d}", w.Client_ID, w.Commercial, w.Equipe, w.Zone, rng.choice(list(FAM)), "Prospection", contact, contact + pd.Timedelta(days=int(rng.integers(2, 8))),
                      contact + pd.Timedelta(days=int(rng.integers(15, 60))), round(jitter(w.Montant, .35), 2), "Perdu", "Perdu"))
for k in range(70):
    c = COM[rng.integers(len(COM))]; z = c[2][0]; contact = D1 - pd.Timedelta(days=int(rng.integers(1, 80))); did += 1
    et = rng.choice(["Prospect", "Devis envoyé", "Négociation"], p=[.3, .45, .25]); cid = f"C{int(rng.integers(1, 161)):04d}"
    devis.append((f"D{did:05d}", cid, c[0], c[1], z, rng.choice(list(FAM)), "Prospection", contact, contact + pd.Timedelta(days=4) if et != "Prospect" else pd.NaT, pd.NaT, round(jitter(9000, .7), 2), "En cours", et))
V = pd.DataFrame(vent, columns="Commande_ID Date Client_ID Commercial Equipe Zone Famille Canal CA_HT Cout Devis_ID".split()).sort_values("Date")
V = V[V.Date <= D1]
Dv = pd.DataFrame(devis, columns=won.columns).sort_values("Date_Contact")
Dv = Dv[Dv.Date_Contact.between(D0, D1)]
# objectifs mensuels par commercial
months = pd.period_range(D0, D1, freq="M"); obj = []
for c in COM:
    m = V[V.Commercial == c[0]].groupby(V.Date.dt.to_period("M")).CA_HT.sum()
    base = m.iloc[1:-1].mean() if len(m) > 3 else m.mean()
    for i, p in enumerate(months): obj.append((p.to_timestamp(), c[0], round(base * rng.uniform(1.08, 1.30) * (1 + .006 * i), -2)))
Ob = pd.DataFrame(obj, columns=["Mois", "Commercial", "Objectif_CA"])
C = pd.DataFrame(cli, columns=["Client_ID", "Client", "Type", "Zone", "Commercial"]); C = C[C.Client_ID.isin(V.Client_ID)]
C["Premiere_Commande"] = C.Client_ID.map(V.groupby("Client_ID").Date.min())
V.to_excel(OUT / "Ventes.xlsx", index=False); Dv.to_excel(OUT / "Devis.xlsx", index=False); Ob.to_excel(OUT / "Objectifs.xlsx", index=False); C.to_excel(OUT / "Clients.xlsx", index=False)
cl = Dv[Dv.Statut != "En cours"]
print(f"{len(V)} ventes | CA {V.CA_HT.sum():,.0f} MAD | marge {100*(1-V.Cout.sum()/V.CA_HT.sum()):.1f} % | {len(Dv)} devis | conversion {100*(cl.Statut=='Gagné').mean():.1f} % | {len(C)} clients | panier {V.CA_HT.mean():,.0f}")
print("CA / objectif 2026:", round(100 * V[V.Date.dt.year == 2026].CA_HT.sum() / Ob[Ob.Mois.dt.year == 2026].Objectif_CA.sum(), 1), "%")
print(V.groupby("Commercial").CA_HT.sum().round(0).to_dict())
