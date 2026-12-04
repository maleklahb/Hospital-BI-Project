# Hospital BI Project

Une analyse Power BI de la performance financière des hôpitaux américains de 2011 à 2024, accompagnée d’un workflow de données local construit avec Python, DuckDB, dbt, Docker et Apache Airflow.

Le tableau de bord explore la façon dont les revenus, la rentabilité, le mix de payeurs et les coûts de main-d’œuvre des hôpitaux varient selon l’année, le type de propriété et le type d’établissement. Le dépôt contient également un workflow reproductible qui charge un échantillon d’enregistrements financiers hospitaliers, construit une synthèse annuelle dans dbt et exécute des contrôles de qualité des données à chaque pull request.

## Équipe et contributions

| Membre de l’équipe | Contributions |
| --- | --- |
| **Malek Lahbib** | A nettoyé le jeu de données. A construit les pages 1 à 4 du tableau de bord : **Vue d’ensemble**, **Rentabilité**, **Payer mix** et **Coûts et main-d’œuvre**. |
| **Malek Azzouz** | A construit les pages 5 à 8 du tableau de bord : **Capacité et activité**, **Économie du séjour**, **Créances irrécouvrables** et **Financement COVID**. A construit le workflow dbt (loader, modèles et tests dbt, DAG Airflow et CI). |

## Tableau de bord Power BI

| Page | Ce qu’elle présente | Réalisée par |
| --- | --- | --- |
| **1. Vue d’ensemble** | Revenus patients annuels, charges d’exploitation, nombre d’hôpitaux et revenus par type de propriété | Malek Lahbib |
| **2. Rentabilité** | Marges nettes et d’exploitation, part des hôpitaux déclarant une perte et marge nette par type de propriété | Malek Lahbib |
| **3. Payer mix** | Parts de Medicare, Medicaid et des assureurs commerciaux, pondérées par les revenus, par année et par type de propriété | Malek Lahbib |
| **4. Coûts et main-d’œuvre** | Revenus et coûts par sortie ajustée, coûts de main-d’œuvre horaires et part des coûts de main-d’œuvre de soins directs attribuable au personnel sous contrat | Malek Lahbib |
| **5. Capacité et activité** | Lits d’hôpital et sorties ajustées | Malek Azzouz |
| **6. Économie du séjour** | Revenus et coûts par sortie ajustée, par année et par type de propriété | Malek Azzouz |
| **7. Créances irrécouvrables** | Coûts des patients non assurés et des créances irrécouvrables rapportés aux revenus nets des patients | Malek Azzouz |
| **8. Financement COVID** | Financement déclaré lié à l’urgence de santé publique COVID-19, par année, type de propriété et type d’établissement | Malek Azzouz |

Les quatre premières pages utilisent `Dim_Year[Year]` pour leurs segments d’année et leurs axes de tendance. Une relation active de type un-à-plusieurs entre `Dim_Year[Year]` et `Fact_Finance[Year]` applique l’année de déclaration sélectionnée aux enregistrements financiers. Cela corrige le problème où un graphique pouvait répéter le même total global pour chaque année.

<!-- Après l’export des huit captures d’écran Power BI, les enregistrer dans docs/screenshots/ et les intégrer ici. -->

## Structure du dépôt

```text
Hospital-BI-Project/
├── data-platform/
│   ├── airflow/dags/        # DAG Airflow pour charger et construire les données
│   ├── dbt/                 # Définitions des sources, modèle annuel et tests
│   ├── input/               # CSV d’échantillon et extrait compressé des données hospitalières
│   ├── loader/              # Loader Python CSV vers DuckDB
│   ├── compose.yaml         # Service Airflow local
│   ├── Dockerfile
│   └── requirements.txt
├── powerbi/
│   ├── hospital_dashboard.pbip
│   ├── hospital_dashboard.Report/
│   └── hospital_dashboard.SemanticModel/
├── .github/workflows/
│   └── dbt-build.yml        # dbt build à chaque pull request
└── README.md
```

## Architecture et lignage des données

```mermaid
flowchart LR
    A["CSV d’échantillon"] --> B["Loader Python"]
    B --> C["DuckDB · raw.hospital_finance"]
    C --> D["dbt · analytics.hospital_annual_finance"]
    E["Airflow dans Docker"] --> B
    E --> D
    F["GitHub Actions"] --> G["Chargement de l’échantillon et dbt build"]
    H["Classeur NASHP Hospital Cost Tool"] --> I["Power Query et modèle sémantique"]
    I --> J["Tableau de bord Power BI"]
```

Le dépôt comporte actuellement deux chemins de données. Power BI importe le classeur NASHP Hospital Cost Tool, nettoyé par Malek Lahbib. Le workflow local Airflow et CI, construit par Malek Azzouz, charge `data-platform/input/hospitals.csv` et construit une vue financière annuelle dans DuckDB. La connexion de cette vue à Power BI et l’adoption de l’extrait hospitalier comme source du workflow restent à faire.

### Lignage dbt

```text
input/hospitals.csv
    → loader/load.py
    → raw.hospital_finance
    → analytics.hospital_annual_finance
```

Le loader remplace la table brute à chaque instantané et lit les identifiants d’hôpitaux comme du texte afin de conserver les zéros initiaux. La vue dbt produit une ligne par année de déclaration. Les tests vérifient que les identifiants d’hôpitaux et les années de la source sont présents, et que la vue annuelle contient une année unique et non nulle par ligne.

## Dictionnaire de données

| Champ | Définition |
| --- | --- |
| `ccn` | Identifiant de l’hôpital issu du champ source `CCN#`, stocké sous forme de texte |
| `reporting_year` | Année de déclaration utilisée pour regrouper les enregistrements financiers |
| `hospital_count` | Nombre d’identifiants d’hôpitaux distincts pour l’année de déclaration |
| `net_patient_revenue` | Revenu net des patients, additionné dans la vue annuelle |
| `operating_expenses` | Charges d’exploitation, additionnées dans la vue annuelle |
| `net_income` | Résultat net déclaré (bénéfice ou perte), additionné dans la vue annuelle |
| `net_margin` | Résultat net total divisé par le revenu net total des patients. Renvoie null lorsque le revenu total est nul |

Dans le tableau de bord, les pourcentages du mix de payeurs sont pondérés par le revenu net des patients pour les enregistrements disposant d’une valeur déclarée pour ce payeur. Les revenus et coûts par sortie ajustée divisent les totaux correspondants par le nombre de sorties de patients ajustées.

## Exécuter le projet en local

### Ouvrir le tableau de bord

1. Ouvrez [`powerbi/hospital_dashboard.pbip`](powerbi/hospital_dashboard.pbip) dans Power BI Desktop.
2. Pour actualiser les données importées sur une nouvelle machine, procurez-vous le classeur NASHP Hospital Cost Tool utilisé par le modèle.
3. Dans **Transformer les données**, mettez à jour le chemin source de la requête `Downloadable` vers votre copie locale de `NASHP 2011-2024 HCT Data 2025 Dec.xlsx`. La requête attend une feuille nommée `Downloadable`.
4. Appliquez les modifications et actualisez le rapport. Un clone neuf nécessite le classeur source pour alimenter le modèle importé, car le cache de données Power BI est exclu de Git.

### Exécuter le workflow d’échantillon avec Docker et Airflow

Lancez Docker Desktop, puis exécutez la commande suivante depuis la racine du dépôt :

```sh
docker compose -f data-platform/compose.yaml up --build
```

Ouvrez Airflow à l’adresse [localhost:8080](http://localhost:8080), connectez-vous avec les identifiants indiqués par Airflow standalone, puis déclenchez le DAG `hospital_finance`. Il exécute `load_csv` puis `dbt_build`, et il est configuré pour s’exécuter quotidiennement lorsqu’il est activé. L’état de DuckDB est stocké dans un volume Docker.

### Exécuter le workflow d’échantillon sans Docker

Depuis la racine du dépôt, exécutez ce qui suit dans PowerShell avec Python 3.11 :

```powershell
Set-Location data-platform
python -m pip install -r requirements.txt
$env:HOSPITAL_DB = Join-Path (Get-Location).Path 'hospital.duckdb'
python loader/load.py input/hospitals.csv
dbt build --project-dir dbt --profiles-dir dbt
```

## Intégration continue

[Le workflow GitHub Actions](.github/workflows/dbt-build.yml) s’exécute à chaque pull request. Il installe les dépendances Python, charge le CSV d’échantillon versionné dans une base DuckDB temporaire, puis lance `dbt build` pour construire la vue annuelle et exécuter les quatre tests de données.

## État de la vérification

- Les quatre premières pages du rapport ont été vérifiées dans Power BI Desktop. La sélection d’une année filtre les graphiques, et l’effacement de la sélection rétablit la tendance complète.
- Le CSV d’échantillon a été chargé avec succès et les quatre tests de données dbt ont réussi lors d’une exécution locale.
- Une exécution complète de Docker et Airflow sur le jeu de données hospitalier, suivie d’une actualisation de Power BI à partir de la sortie dbt, reste à réaliser.
