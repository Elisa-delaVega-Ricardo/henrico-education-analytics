# Henrico County Education Data Analytics

**Analyzing Virginia Standards of Learning (SOL) Performance for Henrico County Public Schools**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Data Source](https://img.shields.io/badge/Data-VDOE_Open_Data-orange.svg)](https://www.doe.virginia.gov/data-policy-funding/data-reports)

## Overview

This project performs a comprehensive analysis of Virginia Standards of Learning (SOL) test performance for **Henrico County Public Schools**, with comparisons to peer divisions (Richmond City, Chesterfield, Hanover, Fairfax) and the state average. The analysis covers 8 academic years (2015–2024), including COVID-19 impact assessment and recovery tracking.

### Key Analyses
- **Multi-Year Trend Analysis**: SOL pass rates across 5 subject areas over 8 years
- **Regional Benchmarking**: Henrico vs peer divisions and state averages
- **Equity & Achievement Gap Analysis**: Performance disparities across demographic groups (race/ethnicity, economic status, disability status, English learner status)
- **COVID-19 Impact & Recovery**: Learning loss quantification and recovery index by subject
- **Statistical Modeling**: T-tests, ANOVA, correlation analysis, and linear regression projections
- **Executive Dashboard**: Publication-ready summary for stakeholder presentations

## Data Sources

All data is sourced from the **Virginia Department of Education (VDOE)** public datasets:

| Dataset | Source | Years |
|---------|--------|-------|
| SOL Pass Rates (Division Subject-Area) | [VDOE Statistics & Reports](https://www.doe.virginia.gov/data-policy-funding/data-reports/statistics-reports/sol-test-pass-rates-other-results) | 2015-2024 |
| Enrollment & Demographics | [VDOE Fall Membership](https://www.doe.virginia.gov/data-policy-funding/data-reports/statistics-reports/enrollment-demographics) | 2015-2024 |
| Graduation & Dropout Rates | [VDOE Graduation Reports](https://www.doe.virginia.gov/data-policy-funding/data-reports/statistics-reports/graduation-completion-dropout-postsecondary-data) | 2015-2024 |
| School Accreditation | [VDOE Accreditation Ratings](https://www.doe.virginia.gov/data-policy-funding/data-reports/statistics-reports/accreditation-federal-reports/school-accreditation-ratings) | 2017-2025 |

> **Note**: The repository includes sample data that mirrors the real VDOE data structure. To use real data, run `python src/download_vdoe_data.py`.

## Project Structure

```
henrico-education-analytics/
├── README.md
├── requirements.txt
├── data/                          # Data files
│   ├── sol_pass_rates.csv
│   ├── enrollment_demographics.csv
│   └── graduation_dropout_rates.csv
├── src/                           # Source code
│   ├── generate_sample_data.py    # Sample data generator
│   ├── download_vdoe_data.py      # Real VDOE data downloader
│   ├── analysis_pipeline.py       # Main analysis pipeline
│   └── create_visualizations.py   # Visualization module
├── visualizations/                # Output charts (10 publication-ready PNGs)
│   ├── 01_henrico_subject_trends.png
│   ├── 02_division_comparison.png
│   ├── 03_equity_achievement_gaps.png
│   ├── 04_covid_impact_heatmap.png
│   ├── 05_gap_trends.png
│   ├── 06_henrico_vs_state_projection.png
│   ├── 07_graduation_comparison.png
│   ├── 08_subject_distribution.png
│   ├── 09_math_by_grade_heatmap.png
│   └── 10_executive_dashboard.png
└── reports/                       # Analysis outputs
    ├── analysis_results.json
    ├── henrico_sol_summary.csv
    ├── henrico_equity_report.csv
    └── division_comparison.csv
```

## Quick Start

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/henrico-education-analytics.git
cd henrico-education-analytics

# Install dependencies
pip install -r requirements.txt

# Generate sample data (or download real data)
python src/generate_sample_data.py
# python src/download_vdoe_data.py  # For real VDOE data

# Run the analysis pipeline
python src/analysis_pipeline.py

# Generate visualizations
python src/create_visualizations.py
```

## Sample Visualizations

### SOL Pass Rate Trends
![Subject Trends](visualizations/01_henrico_subject_trends.png)

### Regional Division Comparison
![Division Comparison](visualizations/02_division_comparison.png)

### Equity Achievement Gap Analysis
![Equity Gaps](visualizations/03_equity_achievement_gaps.png)

### COVID-19 Impact & Recovery
![COVID Heatmap](visualizations/04_covid_impact_heatmap.png)

### Executive Summary Dashboard
![Executive Dashboard](visualizations/10_executive_dashboard.png)

## Statistical Methods

| Method | Application | Key Finding |
|--------|-------------|-------------|
| Independent T-Test | Pre- vs Post-COVID pass rates | Statistically significant decline |
| One-Way ANOVA | Cross-demographic performance | Significant differences across groups |
| Pearson Correlation | Economic disadvantage vs pass rate | Negative correlation |
| Linear Regression | Trend projection (2025-2026) | Recovery trajectory modeling |
| Cohen's d | Effect size of COVID impact | Quantifies practical significance |

## Tools & Technologies

- **Python 3.9+** — Core programming language
- **pandas** — Data manipulation and analysis
- **NumPy** — Numerical computing
- **matplotlib / seaborn** — Data visualization
- **scikit-learn** — Machine learning (Linear Regression)
- **SciPy** — Statistical testing (t-test, ANOVA, Pearson correlation)

## Key Findings

1. **COVID-19 caused a significant drop** in SOL pass rates across all subjects during 2020-2021, with Mathematics and Science most affected.
2. **Achievement gaps widened** during the pandemic, particularly for economically disadvantaged students and students with disabilities.
3. **Recovery is underway** but uneven — English/Reading has recovered faster than Mathematics.
4. **Henrico County consistently outperforms** the state average and Richmond City, but trails Hanover and Fairfax counties.
5. **Demographic disparities persist** with gaps exceeding 15 percentage points for some subgroups.

## Relevance to K-12 Data Analytics

This project demonstrates competencies in:
- **Educational data management** and quality assurance
- **Federal/state accountability systems** (Virginia SOL, ESSA)
- **Equity analysis** aligned with division strategic goals
- **Data literacy training** — clear, actionable reports for diverse audiences
- **Statistical rigor** with appropriate methodology selection
- **Dashboard design** for executive stakeholder communication

## Author

**Elisa de la Vega Ricardo**
- M.S. Data Science (in progress) — UVA (2024 - May 2026)
- B.S. Data Analytics — University of Richmond (2021 - 2023)
- [LinkedIn](https://www.linkedin.com/in/elisa-delavega-ricardo/) | [Email](elisa.delavegaricardo@richmond.edu)

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

## Acknowledgments

- [Virginia Department of Education](https://www.doe.virginia.gov/) for making education data publicly accessible
- [Virginia Open Data Portal](https://data.virginia.gov/) for data hosting
- Henrico County Public Schools for their commitment to data-driven decision-making
