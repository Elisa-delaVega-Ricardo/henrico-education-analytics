"""
Virginia SOL Data - Sample Data Generator
==========================================
Generates realistic sample data mirroring the VDOE Division Subject-Area format.
Use this for development/demo. Replace with real data using download_vdoe_data.py.

Data structure based on: https://www.doe.virginia.gov/data-policy-funding/data-reports/statistics-reports/sol-test-pass-rates-other-results
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)

# ── Configuration ──────────────────────────────────────────────────────────────
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Virginia school divisions to include (Henrico + comparison divisions)
DIVISIONS = {
    '036': 'Henrico County',
    '087': 'Richmond City',
    '041': 'Chesterfield County',
    '043': 'Hanover County',
    '029': 'Fairfax County',
    '000': 'State Total',
}

SUBJECTS = ['English: Reading', 'English: Writing', 'Mathematics', 'Science', 'History & Social Science']

GRADES = ['Grade 3', 'Grade 4', 'Grade 5', 'Grade 6', 'Grade 7', 'Grade 8', 'End of Course']

DEMOGRAPHIC_GROUPS = [
    'All Students',
    'Male', 'Female',
    'White', 'Black', 'Hispanic', 'Asian',
    'Economically Disadvantaged', 'Not Economically Disadvantaged',
    'Students with Disabilities', 'Students without Disabilities',
    'English Learners', 'Not English Learners',
]

# Academic years (2019-2020 missing due to COVID cancellation)
YEARS = ['2015-2016', '2016-2017', '2017-2018', '2018-2019',
         '2020-2021', '2021-2022', '2022-2023', '2023-2024']

# ── Baseline pass rates (approximate real patterns) ────────────────────────────
BASELINE_RATES = {
    'Henrico County':     {'English: Reading': 78, 'English: Writing': 76, 'Mathematics': 80, 'Science': 79, 'History & Social Science': 82},
    'Richmond City':      {'English: Reading': 58, 'English: Writing': 55, 'Mathematics': 53, 'Science': 55, 'History & Social Science': 58},
    'Chesterfield County':{'English: Reading': 81, 'English: Writing': 79, 'Mathematics': 82, 'Science': 82, 'History & Social Science': 85},
    'Hanover County':     {'English: Reading': 87, 'English: Writing': 85, 'Mathematics': 88, 'Science': 87, 'History & Social Science': 89},
    'Fairfax County':     {'English: Reading': 83, 'English: Writing': 81, 'Mathematics': 84, 'Science': 83, 'History & Social Science': 86},
    'State Total':        {'English: Reading': 77, 'English: Writing': 74, 'Mathematics': 78, 'Science': 77, 'History & Social Science': 80},
}

# COVID impact modifiers (2020-2021 dip, gradual recovery)
COVID_IMPACT = {
    '2015-2016': 0,  '2016-2017': 0.5, '2017-2018': 1.0, '2018-2019': 1.5,
    '2020-2021': -12, '2021-2022': -6, '2022-2023': -2.5, '2023-2024': 0,
}

# Demographic gaps (percentage points below 'All Students')
DEMOGRAPHIC_GAPS = {
    'All Students': 0, 'Male': -1, 'Female': 1,
    'White': 5, 'Black': -12, 'Hispanic': -8, 'Asian': 8,
    'Economically Disadvantaged': -15, 'Not Economically Disadvantaged': 7,
    'Students with Disabilities': -25, 'Students without Disabilities': 4,
    'English Learners': -18, 'Not English Learners': 3,
}

# Grade-level variation
GRADE_ADJUST = {
    'Grade 3': 2, 'Grade 4': 1, 'Grade 5': 0, 'Grade 6': -1,
    'Grade 7': -2, 'Grade 8': -3, 'End of Course': 1,
}


def generate_sol_data():
    """Generate full multi-year SOL dataset."""
    records = []

    for year in YEARS:
        for div_code, div_name in DIVISIONS.items():
            for subject in SUBJECTS:
                for grade in GRADES:
                    for demo in DEMOGRAPHIC_GROUPS:
                        base = BASELINE_RATES[div_name][subject]
                        rate = (
                            base
                            + COVID_IMPACT[year]
                            + DEMOGRAPHIC_GAPS[demo]
                            + GRADE_ADJUST[grade]
                            + np.random.normal(0, 2.5)
                        )
                        rate = np.clip(rate, 5, 99)

                        # Generate test counts
                        if div_name == 'State Total':
                            n_total = np.random.randint(50000, 120000)
                        elif div_name == 'Fairfax County':
                            n_total = np.random.randint(8000, 20000)
                        elif div_name in ('Henrico County', 'Chesterfield County'):
                            n_total = np.random.randint(3000, 8000)
                        else:
                            n_total = np.random.randint(1000, 5000)

                        # Adjust counts for demographic subgroups
                        if demo not in ('All Students',):
                            n_total = int(n_total * np.random.uniform(0.08, 0.45))

                        n_pass = int(n_total * rate / 100)
                        n_fail = n_total - n_pass
                        avg_score = int(np.clip(300 + rate * 2.5 + np.random.normal(0, 10), 200, 580))

                        records.append({
                            'School Year': year,
                            'Division Number': div_code,
                            'Division Name': div_name,
                            'Subject': subject,
                            'Grade/Course': grade,
                            'Demographic Group': demo,
                            'Total Tests': n_total,
                            'Total Pass': n_pass,
                            'Total Fail': n_fail,
                            'Pass Rate (%)': round(rate, 1),
                            'Avg Scaled Score': avg_score,
                        })

    df = pd.DataFrame(records)
    return df


def generate_enrollment_data():
    """Generate enrollment demographics data."""
    records = []
    for year in YEARS:
        for div_code, div_name in DIVISIONS.items():
            if div_name == 'State Total':
                total = np.random.randint(1250000, 1300000)
            elif div_name == 'Fairfax County':
                total = np.random.randint(185000, 195000)
            elif div_name in ('Henrico County', 'Chesterfield County'):
                total = np.random.randint(48000, 55000)
            else:
                total = np.random.randint(15000, 30000)

            pct_white = np.random.uniform(0.25, 0.55)
            pct_black = np.random.uniform(0.20, 0.40)
            pct_hispanic = np.random.uniform(0.10, 0.25)
            pct_asian = 1 - pct_white - pct_black - pct_hispanic
            pct_asian = max(0.03, pct_asian)
            # Normalize
            s = pct_white + pct_black + pct_hispanic + pct_asian
            pct_econ_dis = np.random.uniform(0.30, 0.65)

            records.append({
                'School Year': year,
                'Division Number': div_code,
                'Division Name': div_name,
                'Total Enrollment': total,
                'Pct White': round(pct_white / s * 100, 1),
                'Pct Black': round(pct_black / s * 100, 1),
                'Pct Hispanic': round(pct_hispanic / s * 100, 1),
                'Pct Asian': round(pct_asian / s * 100, 1),
                'Pct Economically Disadvantaged': round(pct_econ_dis * 100, 1),
            })
    return pd.DataFrame(records)


def generate_graduation_data():
    """Generate graduation and dropout rate data."""
    records = []
    base_grad = {'Henrico County': 90, 'Richmond City': 78, 'Chesterfield County': 93,
                 'Hanover County': 95, 'Fairfax County': 93, 'State Total': 91}

    for year in YEARS:
        for div_code, div_name in DIVISIONS.items():
            grad_rate = base_grad[div_name] + np.random.normal(0, 1.5) + (COVID_IMPACT[year] * 0.3)
            grad_rate = np.clip(grad_rate, 60, 99)
            dropout_rate = np.clip(100 - grad_rate - np.random.uniform(3, 8), 0.5, 15)

            records.append({
                'School Year': year,
                'Division Number': div_code,
                'Division Name': div_name,
                'On-Time Graduation Rate (%)': round(grad_rate, 1),
                'Dropout Rate (%)': round(dropout_rate, 1),
            })
    return pd.DataFrame(records)


if __name__ == '__main__':
    print("Generating sample Virginia SOL data...")

    sol_df = generate_sol_data()
    enroll_df = generate_enrollment_data()
    grad_df = generate_graduation_data()

    sol_df.to_csv(os.path.join(OUTPUT_DIR, 'sol_pass_rates.csv'), index=False)
    enroll_df.to_csv(os.path.join(OUTPUT_DIR, 'enrollment_demographics.csv'), index=False)
    grad_df.to_csv(os.path.join(OUTPUT_DIR, 'graduation_dropout_rates.csv'), index=False)

    print(f"  ✓ SOL Pass Rates: {len(sol_df):,} records")
    print(f"  ✓ Enrollment Demographics: {len(enroll_df):,} records")
    print(f"  ✓ Graduation/Dropout Rates: {len(grad_df):,} records")
    print(f"\nFiles saved to: {os.path.abspath(OUTPUT_DIR)}")
    print("\n💡 Replace these with real VDOE data using: python src/download_vdoe_data.py")
