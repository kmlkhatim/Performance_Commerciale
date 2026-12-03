// Requête "Devis" : opportunités / devis, cycle de vente (jours entre 1er contact et signature)
let
    Source  = Excel.Workbook(File.Contents(p_Dossier & "\Devis.xlsx"), true, true),
    Feuille = Source{0}[Data],
    Types   = Table.TransformColumnTypes(Feuille, {{"Devis_ID", type text}, {"Client_ID", type text}, {"Commercial", type text}, {"Zone", type text}, {"Famille", type text},
                {"Canal", type text}, {"Date_Contact", type date}, {"Date_Devis", type date}, {"Date_Signature", type date}, {"Montant", type number}, {"Statut", type text}, {"Etape", type text}}),
    Cycle   = Table.AddColumn(Types, "Cycle_j", each if [Statut] = "Gagné" and [Date_Signature] <> null then Duration.Days([Date_Signature] - [Date_Contact]) else null, Int64.Type)
in
    Cycle
