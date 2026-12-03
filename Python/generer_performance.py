#!/usr/bin/env python3
"""
Dashboard PERFORMANCE COMMERCIALE interactif : CA & marge, conversion, panier moyen, pipeline & cycle de vente, rétention.
Lit Ventes/Devis/Objectifs/Clients (.xlsx) dans Donnees, écrit Export/KPI_Performance.xlsx et UN fichier HTML autonome.

  python3 creer_donnees_exemple.py           # (une fois) données fictives
  python3 generer_performance.py --open      # -> Export/dashboard_performance.html
  python3 generer_performance.py --source MON_DOSSIER --cdn
"""
from __future__ import annotations
import argparse, json, re, ssl, sys, urllib.request, webbrowser
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent; BASE = HERE.parent
SRC, OUT, XLS = BASE / "Donnees", BASE / "Export" / "dashboard_performance.html", BASE / "Export" / "KPI_Performance.xlsx"
TEMPLATE, VENDOR = HERE / "dashboard_performance_template.html", HERE / "vendor" / "chart.umd.js"
URLS = ["https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js", "https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.js", "https://unpkg.com/chart.js@4.4.7/dist/chart.umd.js"]
FICHIERS = {"ventes": "Ventes.xlsx", "devis": "Devis.xlsx", "objectifs": "Objectifs.xlsx", "clients": "Clients.xlsx"}
COLONNES = {"ventes": ["Commande_ID", "Date", "Client_ID", "Commercial", "Equipe", "Zone", "Famille", "Canal", "CA_HT", "Cout"],
            "devis": ["Devis_ID", "Client_ID", "Commercial", "Equipe", "Zone", "Famille", "Canal", "Date_Contact", "Date_Devis", "Date_Signature", "Montant", "Statut", "Etape"],
            "objectifs": ["Mois", "Commercial", "Objectif_CA"], "clients": ["Client_ID", "Client", "Type", "Zone", "Commercial", "Premiere_Commande"]}
DATES = {"ventes": ["Date"], "devis": ["Date_Contact", "Date_Devis", "Date_Signature"], "objectifs": ["Mois"], "clients": ["Premiere_Commande"]}


def lire(dossier: Path) -> dict[str, pd.DataFrame]:
    t = {}
    for k, f in FICHIERS.items():
        p = dossier / f
        if not p.exists():
            sys.exit(f"Fichier manquant : {p}\n(lancez d'abord creer_donnees_exemple.py pour des données de démonstration)")
        d = pd.read_excel(p); manque = [c for c in COLONNES[k] if c not in d.columns]
        if manque: sys.exit(f"{f} : colonnes manquantes {manque}")
        for c in DATES[k]: d[c] = pd.to_datetime(d[c])
        t[k] = d
    return t


def calculer(t):
    v = t["ventes"].copy(); v["Marge"] = (v.CA_HT - v.Cout).round(2)
    d = t["devis"].copy(); d["Cycle_j"] = (d.Date_Signature - d.Date_Contact).dt.days.where(d.Statut == "Gagné")
    o = t["objectifs"].copy(); o["Mois"] = o.Mois.dt.strftime("%Y-%m")
    c = t["clients"].copy()
    return {"ventes": v, "devis": d, "objectifs": o, "clients": c}


def commerciaux(k):
    v, d = k["ventes"], k["devis"]; cl = d[d.Statut != "En cours"]
    g = v.groupby("Commercial").agg(CA_HT=("CA_HT", "sum"), Marge=("Marge", "sum"), Commandes=("Commande_ID", "count"))
    g["Marge_pct"] = (100 * g.Marge / g.CA_HT).round(1); g["Panier_moyen"] = (g.CA_HT / g.Commandes).round(0)
    g["Conversion_pct"] = (100 * cl.groupby("Commercial").Statut.apply(lambda s: (s == "Gagné").mean())).round(1)
    g["Cycle_moyen_j"] = d.groupby("Commercial").Cycle_j.mean().round(1)
    g["Pipeline_ouvert"] = d[d.Statut == "En cours"].groupby("Commercial").Montant.sum().round(0)
    return g.reset_index()


def records(df):
    d = df.copy()
    for c in d.columns:
        if pd.api.types.is_datetime64_any_dtype(d[c]): d[c] = d[c].dt.strftime("%Y-%m-%d")
    d = d.round(2).astype(object).where(d.notna(), None); out = []
    for row in d.to_dict("records"):
        o = {}
        for k, val in row.items():
            val = val.item() if hasattr(val, "item") else val
            o[k] = int(val) if isinstance(val, float) and val.is_integer() else val
        out.append(o)
    return out


def ecrire_excel(k):
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    XLS.parent.mkdir(parents=True, exist_ok=True)
    feuilles = {"KPI_Ventes": k["ventes"], "KPI_Devis": k["devis"], "KPI_Objectifs": k["objectifs"], "KPI_Clients": k["clients"], "KPI_Commerciaux": commerciaux(k)}
    with pd.ExcelWriter(XLS, engine="openpyxl", datetime_format="DD/MM/YYYY", date_format="DD/MM/YYYY") as w:
        for name, df in feuilles.items():
            df.to_excel(w, sheet_name=name, index=False); ws = w.sheets[name]
            for i, col in enumerate(df.columns, 1):
                h = ws.cell(1, i); h.fill = PatternFill("solid", fgColor="5B3A29"); h.font = Font(bold=True, color="FFFFFF"); h.alignment = Alignment(horizontal="center")
                ws.column_dimensions[get_column_letter(i)].width = min(30, max(12, len(str(col)) + 3))
            ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions


def resume(k):
    v, d = k["ventes"], k["devis"]; cl = d[d.Statut != "En cours"]
    print(f"  CA {v.CA_HT.sum():,.0f} MAD | marge {100 * v.Marge.sum() / v.CA_HT.sum():.1f} % | panier {v.CA_HT.mean():,.0f} | conversion {100 * (cl.Statut == 'Gagné').mean():.1f} % | cycle {d.Cycle_j.mean():.1f} j | pipeline {d[d.Statut == 'En cours'].Montant.sum():,.0f} MAD")


def valide(js): return len(js) > 100_000 and "Chart.js" in js[:400_000]


def charger_chartjs(chemin):
    if chemin:
        js = chemin.read_text(encoding="utf-8")
        if not valide(js): sys.exit(f"{chemin} ne ressemble pas à Chart.js (chart.umd.js attendu).")
        return js
    if VENDOR.exists() and valide(VENDOR.read_text(encoding="utf-8")): return VENDOR.read_text(encoding="utf-8")
    derniere = None
    for url in URLS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30, context=ssl.create_default_context()) as r: js = r.read().decode("utf-8")
            if valide(js): VENDOR.parent.mkdir(exist_ok=True); VENDOR.write_text(js, encoding="utf-8"); return js
        except Exception as ex: derniere = ex
    sys.exit(f"Téléchargement de Chart.js impossible ({derniere}).\nTéléchargez {URLS[0]} puis relancez avec --chartjs CHEMIN, ou utilisez --cdn.")


def generer(source, sortie, chartjs, cdn, exemple):
    k = calculer(lire(source)); ecrire_excel(k)
    data = {n: records(df) for n, df in k.items()}
    data["ref"] = k["ventes"].Date.max().strftime("%Y-%m-%d"); data["source"] = source.name; data["sample"] = exemple
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = TEMPLATE.read_text(encoding="utf-8")
    lib = f'<script src="{URLS[0]}"></script>' if cdn else "<script>/* Chart.js (intégré) */\n" + charger_chartjs(chartjs).replace("</script", "<\\/script") + "\n</script>"
    html = html.replace("<!--CHARTJS-->", lib, 1)
    html, n = re.subn(r'(<script id="sample" type="application/json">).*?(</script>)', lambda m: m.group(1) + js + m.group(2), html, count=1, flags=re.S)
    if n != 1: sys.exit('Gabarit invalide : balise <script id="sample"> introuvable.')
    sortie.parent.mkdir(parents=True, exist_ok=True); sortie.write_text(html, encoding="utf-8")
    print(f"{sortie}  [{'Chart.js en ligne' if cdn else 'autonome'}, {sortie.stat().st_size // 1024} Ko] | {XLS.name} écrit"); resume(k)


def main():
    ap = argparse.ArgumentParser(description="Dashboard performance commerciale.")
    ap.add_argument("--source", type=Path, default=SRC); ap.add_argument("--out", type=Path, default=OUT); ap.add_argument("--chartjs", type=Path)
    ap.add_argument("--cdn", action="store_true"); ap.add_argument("--sample", action="store_true"); ap.add_argument("--open", action="store_true")
    a = ap.parse_args(); generer(a.source, a.out, a.chartjs, a.cdn, a.sample)
    if a.open: webbrowser.open(a.out.resolve().as_uri())


if __name__ == "__main__": main()
