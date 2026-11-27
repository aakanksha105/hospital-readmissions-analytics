# Hospital Readmissions | CMS Healthcare Analytics

**Business question.** Where should a hospital quality team look first for unusually high 30-day readmission rates?

[View live Tableau dashboard](https://public.tableau.com/app/profile/aakanksha.bhondve/viz/Hospital_Readmissions_Presentation_Tableau/HospitalReadmissionsOverview) · [Download Tableau workbook](tableau/Hospital_Readmissions_Presentation_Tableau.twbx) · [SQL cleaning and KPI definitions](sql/analysis.sql) · [CMS source](https://data.cms.gov/provider-data/dataset/632h-zaca)

![Hospital readmissions dashboard](images/dashboard.png)

## Three findings

1. The average reported hospital rate was **21.38%** for heart failure, **19.90%** for COPD and **17.34%** for pneumonia. The eligible cohorts differ by condition.
2. **3,243 of 4,787** listed hospitals had a reported heart-failure rate (**67.7%**). Coverage belongs alongside any state comparison.
3. Among **2,425** hospitals with a reported heart-failure rate and at least 100 eligible cases, rates ranged from **17.1% to 29.3%**.

**Recommendation.** Prioritize a review of discharge and follow-up practices at high-rate, higher-volume sites after checking CMS comparison categories, available uncertainty estimates, and reporting coverage.

## Data and methods

CMS Provider Data Catalog, *Unplanned Hospital Visits – Hospital*. Included four measures and 19,148 hospital-measure records. Readmission scores cover July 2023–June 2025. Heart failure excess days in acute care cover July 2022–June 2025 and are reported per 100 discharges relative to expectation. This extract supports cross-sectional analysis. A trend or inpatient length-of-stay analysis needs additional historical extracts or a separate length-of-stay source.

SQL keeps facility IDs as text, parses reporting dates, converts unavailable scores and denominators to null, and computes coverage at the state/measure grain. Means give equal weight to each scored hospital, so they estimate the mean hospital score. CMS risk-standardizes readmission rates. Rankings are descriptive, restricted to a single measure and reporting window, and use a portfolio-defined 100-case screen. They do not establish statistically significant differences.

## Reproduce the analysis

Run `python3 build.py` from the repository root. Python 3 with SQLite window-function support is sufficient. The script reads `data/`, executes the SQL in `sql/`, and rewrites the CSVs in `results/`.

Open the packaged workbook from `tableau/` in Tableau Public or Tableau Desktop. The workbook includes the dashboard's embedded summary extract. The build script regenerates the SQL results.
