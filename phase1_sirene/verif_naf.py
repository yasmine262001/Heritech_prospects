import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PARQUET_FILE = BASE_DIR / "data" / "raw" / "StockEtablissement_utf8.parquet"
if not PARQUET_FILE.exists():
    raise FileNotFoundError(f"Parquet file not found: {PARQUET_FILE}")

df = pd.read_parquet(PARQUET_FILE, columns=[
    "activitePrincipaleEtablissement",
    "trancheEffectifsEtablissement"
])

# Voir les 20 premiers codes NAF des entreprises avec effectif cible
tranches = ["31","32","41","42","51","52"]
df_test = df[df["trancheEffectifsEtablissement"].isin(tranches)]

print("Exemples de codes NAF dans la base :")
print(df_test["activitePrincipaleEtablissement"].value_counts().head(30).to_string())