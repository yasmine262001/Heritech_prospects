import pandas as pd
from tqdm import tqdm

print("=== Heritech — Filtrage base SIRENE ===\n")

# ─── FICHIER SOURCE ───────────────────────────────────────────────────────────
FICHIER = r"C:\Users\yrmed\Desktop\heritech_prospects\data\raw\StockEtablissement_utf8.parquet"

# ─── CODES NAF CIBLES ─────────────────────────────────────────────────────────
# Santé / Hospitalier
NAF_SANTE = [
    "86.10Z",  # Activités hospitalières
    "86.21Z",  # Activité des médecins généralistes
    "86.22A",  # Activités de radiodiagnostic et imagerie médicale
    "86.22B",  # Activités chirurgicales
    "86.22C",  # Autres activités spécialisées de médecine
    "86.23Z",  # Pratique dentaire
    "86.90A",  # Ambulances
    "86.90B",  # Laboratoires d'analyses médicales
    "86.90C",  # Centres de collecte et banques d'organes
    "86.90D",  # Activités des infirmiers et sages-femmes
    "86.90E",  # Activités des professionnels de la rééducation
    "86.90F",  # Activités de santé humaine non classées ailleurs
    "87.10A",  # Hébergement médicalisé pour personnes âgées
    "87.10B",  # Hébergement médicalisé pour enfants handicapés
    "87.10C",  # Hébergement médicalisé pour adultes handicapés
    "87.20A",  # Hébergement social pour handicapés mentaux
    "87.20B",  # Hébergement social pour toxicomanes
    "87.30A",  # Hébergement social pour personnes âgées
    "87.30B",  # Hébergement social pour handicapés physiques
    "87.90A",  # Hébergement social pour enfants en difficultés
    "87.90B",  # Hébergement social pour adultes en difficultés
    "88.11Z",  # Action sociale sans hébergement pour personnes âgées
    "88.12Z",  # Action sociale sans hébergement pour handicapés
]

# Sport
NAF_SPORT = [
    "93.11Z",  # Gestion d'installations sportives
    "93.12Z",  # Activités de clubs de sports
    "93.13Z",  # Activités des centres de culture physique
    "93.19Z",  # Autres activités liées au sport
    "93.21Z",  # Activités des parcs d'attractions et parcs à thèmes
    "74.90B",  # Activités spécialisées diverses (agents sportifs)
    "85.51Z",  # Enseignement de disciplines sportives et d'activités de loisirs
]

# Industrie / Finance (secteurs secondaires)
NAF_INDUSTRIE_FINANCE = [
    "24.10Z", "24.20Z", "24.31Z", "24.32Z", "24.33Z", "24.34Z",  # Métallurgie
    "25.11Z", "25.12Z", "25.21Z", "25.29Z",  # Fabrication structures métalliques
    "26.11Z", "26.12Z", "26.20Z", "26.30Z",  # Electronique
    "26.51A", "26.51B", "26.52Z",  # Instruments de mesure
    "27.10Z", "27.11Z", "27.12Z",  # Equipements électriques
    "64.19Z", "64.20Z", "64.30Z",  # Holdings, fonds
    "64.91Z", "64.92Z", "64.99Z",  # Autres activités financières
    "65.12Z", "65.21Z", "65.22Z",  # Assurances
    "70.10Z", "70.21Z", "70.22Z",  # Conseil en gestion
]

# ESN / Conseil IT à EXCLURE
NAF_EXCLUS = [
    "62.01Z",  # Programmation informatique
    "62.02A",  # Conseil en systèmes et logiciels informatiques
    "62.02B",  # Tierce maintenance de systèmes et applications
    "62.03Z",  # Gestion d'installations informatiques
    "62.09Z",  # Autres activités informatiques
    "63.11Z",  # Traitement de données, hébergement
    "63.12Z",  # Portails Internet
    "70.22Z",  # Conseil pour les affaires et la gestion
    "71.12B",  # Ingénierie et études techniques
]

NAF_CIBLES = NAF_SANTE + NAF_SPORT + NAF_INDUSTRIE_FINANCE

# ─── TRANCHES EFFECTIF CIBLES ─────────────────────────────────────────────────
# Codes INSEE des tranches d'effectif
# 21 = 50-99, 22 = 100-199, 31 = 200-249, 32 = 250-499,
# 41 = 500-999, 42 = 1000-1999, 51 = 2000-4999, 52 = 5000-9999
TRANCHES_CIBLES = ["31", "32", "41", "42", "51", "52"]

# ─── CHARGEMENT ──────────────────────────────────────────────────────────────
print("Chargement du fichier SIRENE (peut prendre 1-2 minutes)...")

# On charge uniquement les colonnes utiles pour aller plus vite
COLONNES = [
    "siret",
    "siren",
    "activitePrincipaleEtablissement",
    "trancheEffectifsEtablissement",
    "etatAdministratifEtablissement",
    "libelleCommuneEtablissement",
    "codeCommuneEtablissement",
    "codePostalEtablissement",
    "etablissementSiege",
]
import pyarrow.parquet as pq
#chargement par morceaux 
table = pq.read_table(FICHIER,columns=COLONNES)
df = table.to_pandas()
del table
print(f"Fichier chargé : {len(df):,} établissements au total\n")

# ─── FILTRES ─────────────────────────────────────────────────────────────────
print("Application des filtres...")

# 1. Uniquement les établissements actifs
df_actifs = df[df["etatAdministratifEtablissement"] == "A"]
print(f"  Etablissements actifs : {len(df_actifs):,}")

# 2. Uniquement les sièges sociaux
df_sieges = df_actifs[df_actifs["etablissementSiege"] == True]
print(f"  Sièges sociaux actifs : {len(df_sieges):,}")

# 3. Tranche effectifs cible (250 à 5000 salariés)
df_effectif = df_sieges[df_sieges["trancheEffectifsEtablissement"].isin(TRANCHES_CIBLES)]
print(f"  Après filtre effectif (250-5000) : {len(df_effectif):,}")

# 4. Codes NAF cibles
df_naf = df_effectif[df_effectif["activitePrincipaleEtablissement"].isin(NAF_CIBLES)]
print(f"  Après filtre secteurs cibles : {len(df_naf):,}")

# 5. Exclure les ESN / cabinets conseil IT
df_final = df_naf[~df_naf["activitePrincipaleEtablissement"].isin(NAF_EXCLUS)]
print(f"  Après exclusion ESN/conseil : {len(df_final):,}")

# ─── ENRICHISSEMENT ──────────────────────────────────────────────────────────
print("\nEnrichissement des données...")

# Libellé secteur lisible
def get_secteur(naf):
    if naf in NAF_SANTE:
        return "Santé / Hospitalier"
    elif naf in NAF_SPORT:
        return "Sport"
    elif naf in NAF_INDUSTRIE_FINANCE:
        return "Industrie / Finance"
    else:
        return "Autre"

df_final = df_final.copy()
df_final["secteur_activite"] = df_final["activitePrincipaleEtablissement"].apply(get_secteur)

# Libellé tranche effectif lisible
tranche_labels = {
    "31": "200-249",
    "32": "250-499",
    "41": "500-999",
    "42": "1000-1999",
    "51": "2000-4999",
    "52": "5000-9999",
}
df_final["effectif_tranche"] = df_final["trancheEffectifsEtablissement"].map(tranche_labels)

# Nom de l'entreprise (dénomination usuelle ou raison sociale)
df_final["nom_entreprise"] = df_final["siren"]

# Colonnes de sortie propres
colonnes_export = [
    "siren",
    "siret",
    "nom_entreprise",
    "secteur_activite",
    "activitePrincipaleEtablissement",
    "effectif_tranche",
    "codePostalEtablissement",
    "libelleCommuneEtablissement",
]

# Garder seulement les colonnes qui existent
colonnes_export = [c for c in colonnes_export if c in df_final.columns]
df_export = df_final[colonnes_export].copy()

# Renommer pour la clarté
df_export.columns = [
    "siren", "siret", "nom_entreprise", "secteur",
    "code_naf", "effectif_tranche", "code_postal", "ville"
][:len(colonnes_export)]

# Ajouter colonnes vides pour la suite du processus
df_export["site_web"]            = ""
df_export["contact_nom"]         = ""
df_export["contact_titre"]       = ""
df_export["email_pro"]           = ""
df_export["statut_email"]        = ""
df_export["linkedin_url"]        = ""
df_export["signal_tech"]         = ""
df_export["signal_secu"]         = ""
df_export["signal_rh"]           = ""
df_export["levee_fonds"]         = ""
df_export["score_qualification"] = 0
df_export["temperature_prospect"]= "froid"
df_export["source_collecte"]     = "INSEE SIRENE"
df_export["date_collecte"]       = pd.Timestamp.today().strftime("%Y-%m-%d")
df_export["statut_crm"]          = "A_contacter"
df_export["notes"]               = ""

# ─── EXPORT ──────────────────────────────────────────────────────────────────
print("\nExport des fichiers...")

# CSV
df_export.to_csv("prospects_heritech_phase1.csv", index=False, encoding="utf-8-sig")
print("  prospects_heritech_phase1.csv")

# Excel avec mise en forme basique
with pd.ExcelWriter("prospects_heritech_phase1.xlsx", engine="openpyxl") as writer:
    df_export.to_excel(writer, index=False, sheet_name="Prospects")
    ws = writer.sheets["Prospects"]
    # Ajuster la largeur des colonnes
    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 40)
print("  prospects_heritech_phase1.xlsx")

# ─── RÉSUMÉ ───────────────────────────────────────────────────────────────────
print("\n=== RÉSUMÉ ===")
print(f"Total prospects identifiés : {len(df_export):,}")
print("\nRépartition par secteur :")
print(df_export["secteur"].value_counts().to_string())
print("\nRépartition par tranche d'effectif :")
print(df_export["effectif_tranche"].value_counts().sort_index().to_string())
print("\nTop 10 villes :")
print(df_export["ville"].value_counts().head(10).to_string())
print("\nFichiers générés : prospects_heritech_phase1.csv + .xlsx")
print("\nPhase 1 terminée. Prochaine étape : enrichissement des contacts (Phase 3).")
