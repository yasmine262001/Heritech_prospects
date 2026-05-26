import pandas as pd
from pathlib import Path
import pyarrow.parquet as pq

print("=== Ajout des noms d'entreprises ===\n")

# Charger nos prospects (chemin projet-relatif)
PROSPECTS_FILE = Path(__file__).resolve().parent / "prospects_heritech_phase1.csv"
print("Chargement des prospects...")
if not PROSPECTS_FILE.exists():
    raise FileNotFoundError(f"Fichier prospects introuvable: {PROSPECTS_FILE}")
df_prospects = pd.read_csv(PROSPECTS_FILE, dtype=str)
print(f"Prospects chargés : {len(df_prospects)}")

# Extraire uniquement les SIREN qu'on cherche
siren_cibles = set(df_prospects["siren"].tolist())
print(f"SIREN à rechercher : {len(siren_cibles)}\n")

# Lire le fichier UniteLegale par morceaux
print("Recherche des noms dans StockUniteLegale (patience...)...")
PARQUET_UL = Path(__file__).resolve().parent.parent / "data" / "raw" / "StockUniteLegale_utf8.parquet"
if not PARQUET_UL.exists():
    raise FileNotFoundError(f"Parquet StockUniteLegale introuvable: {PARQUET_UL}")

resultats = []
cols = ["siren", "denominationUniteLegale", "nomUniteLegale", "prenom1UniteLegale"]

# Lire par row-groups pour limiter l'utilisation mémoire
pf = pq.ParquetFile(str(PARQUET_UL))
for i in range(pf.num_row_groups):
    table = pf.read_row_group(i, columns=cols)
    chunk = table.to_pandas()
    filtre = chunk[chunk["siren"].isin(siren_cibles)]
    if len(filtre) > 0:
        resultats.append(filtre)

    if i % 10 == 0:
        trouve = sum(len(r) for r in resultats)
        print(f"  Row group {i} — trouvés : {trouve}/{len(siren_cibles)}")

    if sum(len(r) for r in resultats) >= len(siren_cibles):
        print("  Tous les SIREN trouvés, arrêt anticipé.")
        break

print("\nAssemblage...")
df_noms = pd.concat(resultats, ignore_index=True).drop_duplicates(subset="siren")

# Construire le nom : denomination ou nom+prénom pour les personnes physiques
def get_nom(row):
    if pd.notna(row.get("denominationUniteLegale")) and str(row["denominationUniteLegale"]).strip():
        return str(row["denominationUniteLegale"]).strip()
    prenom = str(row.get("prenom1UniteLegale", "") or "").strip()
    nom = str(row.get("nomUniteLegale", "") or "").strip()
    return f"{prenom} {nom}".strip()

df_noms["nom_entreprise"] = df_noms.apply(get_nom, axis=1)
df_noms = df_noms[["siren", "nom_entreprise"]]

# Jointure
df_final = df_prospects.merge(df_noms, on="siren", how="left", suffixes=("_old", ""))
if "nom_entreprise_old" in df_final.columns:
    df_final.drop(columns=["nom_entreprise_old"], inplace=True)

# Export
df_final.to_csv("prospects_heritech_phase1.csv", index=False, encoding="utf-8-sig")
df_final.to_excel("prospects_heritech_phase1.xlsx", index=False)

print(f"\nNoms ajoutés : {df_final['nom_entreprise'].notna().sum()}/{len(df_final)}")
print("Fichiers mis à jour : prospects_heritech_phase1.csv + .xlsx")
print("\nExemples :")
print(df_final[["siren", "nom_entreprise", "secteur", "ville"]].head(10).to_string())
