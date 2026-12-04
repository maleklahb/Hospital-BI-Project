# Hospital BI Project

Analyse de la performance financière des hôpitaux américains entre 2011 et 2024. Le projet comprend un rapport Power BI à six pages et un pipeline local de démonstration avec Python, DuckDB, dbt, Airflow et Docker.

La question principale est la suivante. **Comment les revenus, les marges et les coûts des hôpitaux évoluent-ils selon l’exercice et le statut de l’établissement ?**

## Jeu de données

Le rapport utilise le classeur hospitalier **NASHP Hospital Cost Tool 2011–2024**. Le National Academy for State Health Policy construit cet outil notamment à partir des rapports annuels de coûts que les hôpitaux transmettent aux Centers for Medicare & Medicaid Services. Les données décrivent les établissements et leurs finances au niveau agrégé. [Source NASHP](https://nashp.org/an-overview-of-the-nashp-hospital-cost-tool-for-2026/) · [Téléchargement et dictionnaire des variables](https://d3g6lgu1zfs2l4.cloudfront.net/)

Le grain d’analyse est **un hôpital pour un exercice**. Le code `CCN#` identifie l’hôpital et `Year` identifie l’année de déclaration. Un même hôpital peut donc apparaître plusieurs fois dans le fichier, une fois pour chaque exercice représenté.

| Famille de données | Exemples de champs | Utilité |
| --- | --- | --- |
| Identification | `CCN#`, nom, État | Identifier et compter les établissements |
| Catégories | `Hospital Ownership Type`, `Facility Type` | Comparer les statuts de propriété et les types de structures |
| Finances | `Net Patient Revenue`, `Operating Expenses`, `Net Income`, `Operating Profit` | Calculer les revenus, le résultat et les marges |
| Payeurs | Parts Medicare, Medicaid et commerciale | Comparer la répartition des payeurs |
| Activité et coûts | `Adjusted Patient Discharges`, `Hospital Operating Costs` | Rapprocher les coûts et les revenus du volume de soins |
| Main-d’œuvre et impayés | Coûts et heures de soins directs, coûts contractuels, `Uninsured and Bad Debt Cost` | Mesurer les coûts de personnel et le poids des impayés et des coûts liés aux patients non assurés |

Pour comparer deux années, la page **Vue d’ensemble** montre aussi le nombre d’hôpitaux représentés. Une variation des totaux peut venir à la fois de l’évolution des établissements et d’un changement des établissements présents dans les données.

## Modèle Power BI

`Fact_Finance` contient les données à analyser. `Dim_Hospital` contient une ligne par hôpital et `Dim_Year` une ligne par année. Elles filtrent la table de faits dans un schéma en étoile.

```text
Dim_Hospital[CCN#]  (1) ───► (*) Fact_Finance[CCN#]
Dim_Year[Year]      (1) ───► (*) Fact_Finance[Year]
```

La relation active sur `Year` fait que chaque point d’une courbe annuelle utilise les enregistrements de son exercice. Sans cette relation, le même total pouvait se répéter pour toutes les années.

## Répartition des six pages

| Personne | Pages | Sujet |
| --- | --- | --- |
| **Malek Lahbib ** | ETL ,Warehouse ,Vue d’ensemble, Rentabilité, Payer mix |
| **Malek A Azzouz ** | Coûts et main-d’œuvre, Économie du séjour, Créances irrécouvrables + Workflow Airflow dbt  | 

### Personne 1 · Revenus, rentabilité et payeurs

#### 1. Vue d’ensemble
<img width="1282" height="722" alt="Capture d&#39;écran 2026-12-04 205437" src="https://github.com/user-attachments/assets/8a6bcd25-b583-42b9-aff8-6224c5feb770" />


| Graphique | Ce qu’il représente |
| --- | --- |
| **Revenus patients et charges par exercice** | Deux courbes comparent, année par année, le total des revenus patients nets et le total des charges d’exploitation. Lis leur évolution et leur écart. Le résultat net déclaré apparaît sur la page Rentabilité sous forme de marge. |
| **Hôpitaux représentés par exercice** | Chaque colonne compte les CCN distincts de l’année. Ce graphique permet de vérifier si la couverture du jeu de données évolue en même temps que les totaux financiers. |
| **Revenus patients par statut** | Chaque barre additionne le revenu patient net des établissements d’un même statut, par exemple public, privé à but non lucratif ou privé à but lucratif. La hauteur du total reflète aussi le nombre et la taille des hôpitaux du groupe. |

**Question à l’oral.** Les revenus et les charges évoluent-ils au même rythme, et combien d’hôpitaux sont représentés chaque année ?

#### 2. Rentabilité
<img width="1275" height="710" alt="Capture d&#39;écran 2026-12-04 210036" src="https://github.com/user-attachments/assets/c4796a49-24f0-421e-8fb5-1d349d29dc29" />


| Graphique | Ce qu’il représente |
| --- | --- |
| **Marge nette et marge d’exploitation par exercice** | Deux courbes en pourcentage. La marge nette divise le résultat net total par le revenu patient net total. La marge d’exploitation utilise le résultat d’exploitation total au numérateur. |
| **Hôpitaux en déficit par exercice** | Pour chaque année, proportion des hôpitaux distincts dont le résultat net déclaré est négatif. Le graphique indique à quel point les pertes sont répandues parmi les établissements. |
| **Marge nette par statut** | Chaque barre représente le résultat net total d’un statut divisé par son revenu patient net total. Tu peux ainsi comparer la rentabilité de groupes dont les revenus totaux sont de tailles différentes. |

**Question à l’oral.** Comment la marge globale évolue-t-elle, et quelle part des établissements enregistre un résultat négatif ?

#### 3. Payer mix
<img width="1272" height="706" alt="Capture d&#39;écran 2026-12-04 210102" src="https://github.com/user-attachments/assets/3224c9e9-b88b-446b-854c-9a93e1c02bc5" />


| Graphique | Ce qu’il représente |
| --- | --- |
| **Parts annuelles des trois payeurs** | Trois courbes suivent les parts Medicare, Medicaid et commerciale. Pour chaque payeur, les parts sont pondérées par le revenu patient net des établissements qui ont renseigné cette part. |
| **Medicare et Medicaid par statut** | Deux barres par statut permettent de comparer côte à côte les parts pondérées de Medicare et Medicaid. |
| **Part commerciale par statut** | Une barre par statut montre la part pondérée attribuée aux payeurs commerciaux. Elle complète la comparaison avec les deux programmes publics. |

**Question à l’oral.** Le profil des payeurs varie-t-il selon l’année et le statut ? Les trois catégories affichées peuvent laisser de la place à d’autres catégories de payeurs.

### Personne 2 · Coûts des soins, personnel et créances

#### 4. Coûts et main-d’œuvre
<img width="1281" height="711" alt="Capture d&#39;écran 2026-12-04 210235" src="https://github.com/user-attachments/assets/4181c92e-f855-428b-84cb-f01800563ca0" />


| Graphique | Ce qu’il représente |
| --- | --- |
| **Revenu et coût par sortie ajustée** | Deux courbes annuelles comparent le revenu patient net et le coût d’exploitation hospitalier, chacun divisé par le volume de sorties ajustées. Ce volume tient compte de l’activité ambulatoire en plus des hospitalisations. L’écart entre les courbes est exprimé par unité d’activité. |
| **Coût horaire des soins directs** | Chaque point divise le coût total de la main-d’œuvre de soins directs par le total des heures de soins directs pour l’année. Il montre l’évolution du coût horaire moyen. |
| **Part du personnel contractuel dans le coût des soins directs** | Chaque point divise le coût du personnel contractuel de soins directs par le coût total de la main-d’œuvre de soins directs. Il s’agit d’une part des dépenses de main-d’œuvre. |

**Question à l’oral.** Comment le coût des soins et celui du personnel évoluent-ils dans le temps ?

#### 5. Économie du séjour
<img width="1270" height="701" alt="Capture d&#39;écran 2026-12-04 210341" src="https://github.com/user-attachments/assets/164172d1-4511-44c8-89a6-520921297664" />


| Graphique | Ce qu’il représente |
| --- | --- |
| **Revenu et coût par sortie ajustée selon l’année** | La page reprend le même indicateur annuel que la page Coûts et main-d’œuvre. Ici, il sert de point de départ à la comparaison entre statuts. |
| **Revenu par sortie ajustée selon le statut** | Pour chaque statut, le revenu patient net total est divisé par le total des sorties ajustées. La barre représente le revenu par unité d’activité. |
| **Coût par sortie ajustée selon le statut** | Pour chaque statut, le coût d’exploitation hospitalier total est divisé par le total des sorties ajustées. Lis les deux graphiques par statut ensemble pour comparer les deux ratios. |

**Question à l’oral.** Les écarts entre statuts viennent-ils du revenu par sortie, du coût par sortie ou des deux ? Ces ratios décrivent les groupes observés. Des différences d’activité et de types de soins peuvent contribuer aux écarts.

#### 6. Créances irrécouvrables
<img width="1265" height="697" alt="Capture d&#39;écran 2026-12-04 210454" src="https://github.com/user-attachments/assets/1cef4dcf-945b-4559-9abd-da66638b21c4" />


Le rapport utilise `Uninsured and Bad Debt Cost`. Le numérateur comprend les coûts liés aux patients non assurés et aux créances irrécouvrables. Le ratio divise ces coûts déclarés par le revenu patient net.

| Graphique | Ce qu’il représente |
| --- | --- |
| **Poids des créances dans le revenu net par exercice** | Une courbe montre comment le ratio évolue selon l’année. Un ratio de 3 % signifie environ 3 de coûts déclarés pour 100 de revenu patient net. |
| **Part des créances par statut** | Une barre par statut de propriété compare le poids relatif de ces coûts dans les revenus de chaque groupe. |
| **Part des créances par type de structure** | Une barre par `Facility Type` compare le même ratio selon la catégorie d’établissement. Cette comparaison utilise le type de structure comme axe. |

**Question à l’oral.** Le poids des impayés et des coûts liés aux patients non assurés varie-t-il entre les années et les groupes d’établissements ?

## Pipeline local

```text
CSV d’exemple → Python → DuckDB → dbt → Vue financière annuelle
               └──── Airflow orchestre les tâches dans Docker ────┘
```

1. `load_csv` charge les données d’exemple dans `raw.hospital_finance` en conservant les zéros initiaux des identifiants.
2. `dbt_build` construit `analytics.hospital_annual_finance` et exécute quatre tests de données. La vue contient une ligne par exercice.
3. [GitHub Actions](.github/workflows/dbt-build.yml) charge le même échantillon et lance `dbt build` à chaque pull request.

Le pipeline a été vérifié sur le CSV de trois lignes. Pour 2024, dbt calcule **2 hôpitaux**, **205 000 de revenu patient net**, **9 000 de résultat net** et **4,39 % de marge nette**. Le rapport Power BI importe actuellement le classeur NASHP. Une sortie dbt au grain hôpital–exercice est nécessaire pour alimenter les six pages.

## Lancer le projet

### Power BI Desktop

Ouvrir [`powerbi/hospital_dashboard.pbip`](powerbi/hospital_dashboard.pbip). Pour actualiser les données sur un autre poste, télécharger le classeur NASHP 2011–2024 puis mettre à jour le chemin du fichier dans la requête Power Query `Downloadable`.

### Airflow et dbt

Depuis la racine du dépôt, avec Docker Desktop démarré :

```powershell
docker compose -f data-platform/compose.yaml up --build -d
```

Ouvrir [Airflow](http://localhost:8080), lancer `hospital_finance` et vérifier la réussite des deux tâches dans **Graph**. Dans les logs de `dbt_build`, `PASS=5` et `ERROR=0` correspondent à une vue construite et quatre tests réussis.
