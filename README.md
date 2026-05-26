# Heritech Group — Base de prospects

Constitution automatisée de la base de données prospects BtoB.  


---

## Objectif

Identifier des entreprises cibles (ETI françaises 250–5 000 salariés, startups en levée, cibles Moyen-Orient) dans les secteurs Sport, Santé, Industrie et Finance, enrichir les contacts DSI / RSSI / CTO, et qualifier les prospects pour l'équipe commerciale.

---

## Structure du repo

```
heritech-prospects/
├── README.md
├── .env.example              ← modèle des clés API à configurer
├── .gitignore
├── requirements.txt
│
├── phase1_sirene/
│   ├── verif_naf.py          ← explorer les codes NAF présents dans la base
│   ├── filtrage_sirene.py    ← filtrage principal (effectif, NAF, secteurs)
│   └── ajout_noms.py         ← enrichissement des dénominations légales
│
├── phase2_signaux/           ← À DÉVELOPPER
│   ├── get_domains.py        ← récupérer les domaines web des entreprises
│   ├── scan_builtwith.py     ← détecter les stacks techniques obsolètes
│   ├── scan_shodan.py        ← détecter les services exposés / ports ouverts
│   ├── scan_hibp.py          ← vérifier les fuites de données (Have I Been Pwned)
│   ├── scan_linkedin_jobs.py ← détecter les offres IT publiées
│   └── merge_signaux.py      ← consolider tous les signaux dans le CSV
│
├── phase3_contacts/          ← À DÉVELOPPER
│   ├── extract_linkedin.py   ← extraction via Phantombuster API
│   ├── enrich_hunter.py      ← emails professionnels via Hunter.io
│   ├── enrich_apollo.py      ← contacts enrichis via Apollo.io
│   └── merge_contacts.py     ← jointure contacts → CSV principal
│
├── phase4_scoring/           ← À DÉVELOPPER
│   └── scoring.py            ← application de la grille de qualification
│
├── phase5_nettoyage/         ← À DÉVELOPPER
│   ├── dedup_clean.py        ← déduplication et normalisation
│   └── verify_emails.py      ← vérification statut email (vérifié / rebond)
│
├── phase6_crm/               ← À DÉVELOPPER
│   ├── export_hubspot.py     ← push des prospects via API HubSpot
│   └── export_csv_final.py   ← export CSV formaté pour import manuel CRM
│
├── data/
│   ├── raw/                  ← fichiers SIRENE source (non versionnés, voir .gitignore)
│   └── output/               ← CSV et Excel produits par les 
```

---

## Prérequis

- Python 3.10+
- Fichiers SIRENE téléchargés depuis [data.gouv.fr](https://www.data.gouv.fr/fr/datasets/base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret/)

Fichiers attendus dans `data/raw/` :
- `StockEtablissement_utf8.parquet`
- `StockUniteLegale_utf8.csv`

### Installation des dépendances

```bash
pip install -r requirements.txt
pip install pyarrow
```

### Configuration des clés API

Copier `.env.example` en `.env` et renseigner les clés :

```bash
cp .env.example .env
```

```
SHODAN_API_KEY=
HUNTER_API_KEY=
APOLLO_API_KEY=
BUILTWITH_API_KEY=
PHANTOMBUSTER_API_KEY=
HIBP_API_KEY=
```

---

## Lancement — dans l'ordre

### Phase 1 — Collecte SIRENE ✅ Terminée

```bash
# 1. Vérifier les codes NAF présents dans la base (optionnel, ~30s)
python phase1_sirene/verif_naf.py

# 2. Filtrer les entreprises cibles (~2-5 min)
python phase1_sirene/filtrage_sirene.py

# 3. Ajouter les dénominations légales (~5-10 min)
python phase1_sirene/ajout_noms.py
```

**Sortie :** `data/output/prospects_heritech_phase1.csv` + `.xlsx`

---

### Phase 2 — Signaux technologiques ⏳ À développer

```bash
python phase2_signaux/get_domains.py       # récupère les domaines web
python phase2_signaux/scan_builtwith.py    # stack technique
python phase2_signaux/scan_shodan.py       # services exposés
python phase2_signaux/scan_hibp.py         # fuites de données
python phase2_signaux/scan_linkedin_jobs.py
python phase2_signaux/merge_signaux.py     # consolide dans le CSV
```

---

### Phase 3 — Contacts ⏳ À développer

**Option manuelle (recommandée pour démarrer) :**
1. Créer un compte [Apollo.io](https://www.apollo.io) (gratuit, 50 exports/mois)
2. Rechercher par titre : DSI, RSSI, Head Infra, CTO — filtrer sur les entreprises de la base
3. Exporter et intégrer dans le fichier Excel

**Startups en levée (Phase 3 bis) :**
1. [Crunchbase](https://www.crunchbase.com) et [Dealroom](https://dealroom.co) — filtrer : France, levée < 12 mois, HealthTech / SportTech / SaaS
2. Exporter et ajouter à la base avec les mêmes colonnes

**Moyen-Orient (Phase 4) :**
1. [MAGNiTT](https://magnitt.com) et [Wamda](https://www.wamda.com) — ETI et startups EAU / Arabie saoudite / Qatar
2. Même structure de colonnes que la base France

**Option automatisée :**
```bash
python phase3_contacts/extract_linkedin.py   # via Phantombuster
python phase3_contacts/enrich_hunter.py      # emails Hunter.io
python phase3_contacts/enrich_apollo.py
python phase3_contacts/merge_contacts.py
```

---

### Phase 4 — Scoring ⏳ À développer (après phases 2 et 3)

```bash
python phase4_scoring/scoring.py
```

**Grille de qualification :**

| Signal | Points |
|--------|--------|
| Levée de fonds récente (< 12 mois) | +3 |
| Domaine compromis (HIBP) | +3 |
| Système exposé (Shodan) | +2 |
| Offre emploi IT publiée (LinkedIn) | +2 |
| Stack obsolète (BuiltWith) | +2 |
| Secteur prioritaire | +1 |
| Zone Moyen-Orient | +1 |
| Taille 250–2 000 salariés | +1 |
| Engagement réseau cyber/IA | +1 |

**Températures :** ≥ 5 → 🔴 Chaud | 2–4 → 🟡 Tiède | 0–1 → 🔵 Froid

---

### Phase 5 — Nettoyage ⏳ À développer

```bash
python phase5_nettoyage/dedup_clean.py
python phase5_nettoyage/verify_emails.py
```

---

### Phase 6 — Export CRM ⏳ À développer

```bash
python phase6_crm/export_csv_final.py
# ou
python phase6_crm/export_hubspot.py    # push direct via API HubSpot
```

**Livraison :** transmettre le CSV final à Loïc DETHIER pour import CRM.

---

## Schéma de la base

| Colonne | Source | Obligatoire |
|---------|--------|-------------|
| siren | INSEE | ✅ |
| siret | INSEE | ✅ |
| nom_entreprise | StockUniteLegale | ✅ |
| secteur | Mapping NAF | ✅ |
| code_naf | INSEE | ✅ |
| effectif_tranche | INSEE | ✅ |
| code_postal | INSEE | ✅ |
| ville | INSEE | ✅ |
| site_web | Pappers / BuiltWith | — |
| contact_nom | LinkedIn / Apollo | ✅ |
| contact_titre | LinkedIn | ✅ |
| email_pro | Hunter / Kaspr | ✅ |
| statut_email | Hunter | ✅ |
| linkedin_url | LinkedIn | — |
| signal_tech | BuiltWith / Wappalyzer | — |
| signal_secu | Shodan / HIBP | — |
| signal_rh | LinkedIn Jobs | — |
| levee_fonds | Crunchbase | — |
| score_qualification | Calcul auto | ✅ |
| temperature_prospect | Calcul auto | ✅ |
| statut_crm | CRM | — |
| date_collecte | Automatique | ✅ |

---

## Points légaux — RGPD

- **Base légale :** intérêt légitime (art. 6.1.f) pour la prospection BtoB
- **Premier email :** mentionner la source de collecte + lien de désinscription
- **Droit d'opposition :** passer `statut_crm` à `Opt-out` immédiatement, ne plus recontacter
- **Durée de conservation :** 3 ans maximum depuis le dernier contact
- **Moyen-Orient :** vérifier conformité PDPL 2021 (EAU) avant envoi depuis la France

---

## Avancement

| Phase | Statut |
|-------|--------|
| Phase 1 — Collecte SIRENE France | ✅ Terminée |
| Phase 2 — Signaux technologiques | ⏳ Script à développer |
| Phase 3 — Contacts DSI / RSSI / CTO | ⏳ Manuel (Apollo) puis automatisé |
| Phase 3 bis — Startups en levée | ⏳ Crunchbase / Dealroom manuellement |
| Phase 4 — Cibles Moyen-Orient | ⏳ MAGNiTT / Wamda manuellement |
| Phase 5 — Scoring et qualification | ⏳ Après phases 2 et 3 |
| Phase 6 — Nettoyage | ⏳ Après enrichissement |
| Phase 7 — Export CRM | ⏳ Livraison à Loïc DETHIER |

---

*Document interne Heritech Group — v1.0 Mai 2026*