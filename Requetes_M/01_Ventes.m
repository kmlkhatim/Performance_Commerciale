// Requête "Ventes" : charge Ventes.xlsx, typage, marge et clés temporelles
let
    Source   = Excel.Workbook(File.Contents(p_Dossier & "\Ventes.xlsx"), true, true),
    Feuille  = Source{0}[Data],
    Types    = Table.TransformColumnTypes(Feuille, {{"Commande_ID", type text}, {"Date", type date}, {"Client_ID", type text}, {"Commercial", type text}, {"Equipe", type text},
                 {"Zone", type text}, {"Famille", type text}, {"Canal", type text}, {"CA_HT", type number}, {"Cout", type number}, {"Devis_ID", type text}}),
    Marge    = Table.AddColumn(Types, "Marge", each [CA_HT] - [Cout], type number),
    Mois     = Table.AddColumn(Marge, "Mois", each Date.ToText([Date], "yyyy-MM"), type text),
    Annee    = Table.AddColumn(Mois, "Annee", each Date.Year([Date]), Int64.Type),
    Propre   = Table.SelectRows(Annee, each [CA_HT] <> null and [CA_HT] > 0)
in
    Propre
