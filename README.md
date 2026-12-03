# Performance Commerciale — Pilotage & Analytics

Solution complète d'analyse et de pilotage de la performance commerciale couvrant l'ensemble du cycle : devis, ventes, clients, objectifs, pipeline et rétention. Le projet associe une préparation de données structurée en **Power Query (langage M)**, une automatisation en **Python** et une restitution visuelle interactive en **HTML / Chart.js**[cite: 1].

---

## Aperçu du tableau de bord

### Vue Direction
Suivi global du chiffre d'affaires HT, atteinte des objectifs, marge brute, taux de conversion, panier moyen et rétention glissante sur 12 mois, avec analyses par mois, zone géographique, canal et famille de produits, ainsi que des leviers d'action[cite: 5].

![Vue direction](https://github.com/kmlkhatim/Performance_Commerciale/blob/main/captures/Vue%20direction.png)[cite: 5]

### Commerciaux
Classement et suivi individuel (CA HT, objectifs, atteinte, marge brute, taux de conversion, panier moyen, cycle de vente et pipeline), évolution mensuelle et journal des dernières commandes[cite: 3].

![Commerciaux](https://github.com/kmlkhatim/Performance_Commerciale/blob/main/captures/Commerciaux.png)[cite: 3]

### Pipeline & conversion
Entonnoir de vente, pipeline ouvert et pondéré par étape, cycle de vente par famille, taux de conversion par commercial et liste des devis en cours à relancer[cite: 4].

![Pipeline & conversion](https://github.com/kmlkhatim/Performance_Commerciale/blob/main/captures/Pipeline%20%26%20conversion.png)[cite: 4]

### Clients & fidélisation
Clients actifs, nouveaux clients vs clients récurrents, taux d'attrition (churn), CA moyen par client, top 10 clients et liste des clients inactifs à relancer[cite: 2].

![Clients & fidélisation](https://github.com/kmlkhatim/Performance_Commerciale/blob/main/captures/Clients%20%26%20fide%CC%81lisation.png)[cite: 2]

---

## Architecture du dépôt

```text
Performance_Commerciale/
├── Donnees/
│   ├── Clients.xlsx
│   ├── Devis.xlsx
│   ├── Objectifs.xlsx
│   └── Ventes.xlsx
├── Requetes_M/
│   ├── 00_Parametre_Dossier.m
│   ├── 01_Ventes.m
│   ├── 02_Devis.m
│   ├── 03_KPI_Commerciaux.m
│   └── 04_KPI_Pipeline_Retention.m
├── Python/
│   ├── creer_donnees_exemple.py
│   ├── generer_performance.py
│   └── dashboard_performance_template.html
├── Export/
│   ├── KPI_Performance.xlsx
│   └── dashboard_performance.html
├── captures/
│   ├── Vue direction.png
│   ├── Commerciaux.png
│   ├── Pipeline & conversion.png
│   └── Clients & fidélisation.png
├── requirements.txt
├── lancer_dashboard.command
└── LISEZMOI.txt
```[cite: 1, 2, 3, 4, 5]

---

## Fonctionnement et stack technique

* **Préparation & modélisation des données (`Requetes_M/`) :** scripts en langage **M** (Power Query) organisés par étapes pour paramétrer le dossier source, traiter les ventes et les devis, et calculer les indicateurs commerciaux, de pipeline et de rétention
* **Traitement & génération (`Python/`) :** scripts Python permettant de générer des données d'exemple (`creer_donnees_exemple.py`), de calculer les indicateurs et d'alimenter le classeur consolidé `Export/KPI_Performance.xlsx` ainsi que le tableau de bord `Export/dashboard_performance.html` à partir du modèle `dashboard_performance_template.html`
* **Visualisation interactive (`Export/dashboard_performance.html`) :** interface web interactive dotée de filtres croisés (Année, Mois, Commercial, Zone, Famille, Canal, Comparaison)[cite: 1, 2, 3, 4, 5]

---

## Démarrage rapide

1. Installez les dépendances Python listées dans `requirements.txt`
2. Placez ou mettez à jour vos fichiers sources dans `Donnees/` (ou générez un jeu de données d'exemple via `Python/creer_donnees_exemple.py`)
3. Exécutez `Python/generer_performance.py` pour mettre à jour les exports dans `Export/`, ou lancez `lancer_dashboard.command` sur macOS pour ouvrir le tableau de bord[cite: 1]

---

## Auteur & liens

* **GitHub :** `[Insérer le lien vers votre profil GitHub]`
* **LinkedIn :** `[Insérer le lien vers votre profil LinkedIn]`
