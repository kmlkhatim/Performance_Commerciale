// Requête "KPI_Pipeline" : valeur du pipeline ouvert (pondérée) par commercial et étape
let
    D      = Table.SelectRows(Devis, each [Statut] = "En cours"),
    Poids  = Table.AddColumn(D, "Poids", each if [Etape] = "Négociation" then 0.7 else if [Etape] = "Devis envoyé" then 0.4 else 0.1, type number),
    Pond   = Table.AddColumn(Poids, "Valeur_Ponderee", each [Montant] * [Poids], type number),
    Groupe = Table.Group(Pond, {"Commercial", "Etape"}, {{"Valeur", each List.Sum([Montant]), type number}, {"Valeur_Ponderee", each List.Sum([Valeur_Ponderee]), type number}, {"Nb", each Table.RowCount(_), Int64.Type}})
in
    Groupe

// ---- Requête "KPI_Retention" (à coller dans une requête séparée) ----
// Rétention 12 mois : clients actifs il y a 12-24 mois qui ont recommandé depuis 12 mois
// let
//     Ref   = List.Max(Ventes[Date]),
//     Base  = List.Distinct(Table.SelectRows(Ventes, each [Date] >= Date.AddDays(Ref, -729) and [Date] <= Date.AddDays(Ref, -365))[Client_ID]),
//     Actif = List.Distinct(Table.SelectRows(Ventes, each [Date] >= Date.AddDays(Ref, -364))[Client_ID]),
//     Taux  = List.Count(List.Intersect({Base, Actif})) / List.Count(Base) * 100
// in  Taux
