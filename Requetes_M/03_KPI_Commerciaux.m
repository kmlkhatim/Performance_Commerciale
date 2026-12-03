// Requête "KPI_Commerciaux" : CA, marge %, panier moyen, objectif et atteinte par commercial (+ conversion)
let
    V   = Ventes,
    G   = Table.Group(V, {"Commercial"}, {{"CA_HT", each List.Sum([CA_HT]), type number}, {"Marge", each List.Sum([Marge]), type number}, {"Commandes", each Table.RowCount(_), Int64.Type}}),
    O   = Table.Group(Table.FromRecords(Json.Document(Json.FromValue(Excel.Workbook(File.Contents(p_Dossier & "\Objectifs.xlsx"), true, true){0}[Data]))), {"Commercial"}, {{"Objectif", each List.Sum([Objectif_CA]), type number}}),
    J   = Table.NestedJoin(G, {"Commercial"}, O, {"Commercial"}, "Obj", JoinKind.LeftOuter),
    Obj = Table.ExpandTableColumn(J, "Obj", {"Objectif"}),
    K1  = Table.AddColumn(Obj, "Marge_pct", each [Marge] / [CA_HT] * 100, type number),
    K2  = Table.AddColumn(K1, "Panier_moyen", each [CA_HT] / [Commandes], type number),
    K3  = Table.AddColumn(K2, "Atteinte_pct", each if [Objectif] = null then null else [CA_HT] / [Objectif] * 100, type number),
    D   = Devis,
    Cl  = Table.SelectRows(D, each [Statut] <> "En cours"),
    C   = Table.Group(Cl, {"Commercial"}, {{"Conversion_pct", each List.Count(List.Select([Statut], (s) => s = "Gagné")) / Table.RowCount(_) * 100, type number}}),
    Fin = Table.ExpandTableColumn(Table.NestedJoin(K3, {"Commercial"}, C, {"Commercial"}, "C", JoinKind.LeftOuter), "C", {"Conversion_pct"})
in
    Fin
