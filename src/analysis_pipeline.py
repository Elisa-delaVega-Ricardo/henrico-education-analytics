"""
Henrico County Education Data Analytics Pipeline
==================================================
Comprehensive analysis of Virginia SOL performance data focused on
Henrico County Public Schools with regional and state comparisons.

Project for: Educational Specialist - Data Analytics & Evaluation
Henrico County Public Schools
"""

import pandas as pd
import numpy as np
from scipy import stats
import os
import json
import warnings
warnings.filterwarnings('ignore')

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.join(os.path.dirname(__file__), '..')
DATA_DIR = os.path.join(BASE_DIR, 'data')
REPORTS_DIR = os.path.join(BASE_DIR, 'reports')
os.makedirs(REPORTS_DIR, exist_ok=True)


class SOLAnalysisPipeline:
    """End-to-end SOL data analysis pipeline."""

    def __init__(self):
        self.sol_df = None
        self.enroll_df = None
        self.grad_df = None
        self.results = {}

    # ── 1. DATA LOADING & CLEANING ─────────────────────────────────────────────

    def load_data(self):
        """Load and validate all datasets."""
        print("\n" + "=" * 70)
        print("  PHASE 1: DATA LOADING & CLEANING")
        print("=" * 70)

        self.sol_df = pd.read_csv(os.path.join(DATA_DIR, 'sol_pass_rates.csv'))
        self.enroll_df = pd.read_csv(os.path.join(DATA_DIR, 'enrollment_demographics.csv'))
        self.grad_df = pd.read_csv(os.path.join(DATA_DIR, 'graduation_dropout_rates.csv'))

        print(f"  ✓ SOL Pass Rates: {self.sol_df.shape[0]:,} records, {self.sol_df.shape[1]} columns")
        print(f"  ✓ Enrollment: {self.enroll_df.shape[0]:,} records")
        print(f"  ✓ Graduation: {self.grad_df.shape[0]:,} records")

        # Data quality checks
        self._validate_data()
        self._clean_data()
        return self

    def _validate_data(self):
        """Run data quality checks."""
        checks = {
            'SOL null values': self.sol_df.isnull().sum().sum(),
            'Pass rates in range': ((self.sol_df['Pass Rate (%)'] >= 0) &
                                     (self.sol_df['Pass Rate (%)'] <= 100)).all(),
            'All years present': self.sol_df['School Year'].nunique(),
            'Henrico data present': 'Henrico County' in self.sol_df['Division Name'].values,
        }
        print("\n  Data Quality Checks:")
        for check, result in checks.items():
            status = "✓" if result else "⚠"
            print(f"    {status} {check}: {result}")

    def _clean_data(self):
        """Clean and standardize data."""
        # Create numeric year for sorting
        self.sol_df['Year'] = self.sol_df['School Year'].apply(
            lambda x: int(x.split('-')[0])
        )
        self.enroll_df['Year'] = self.enroll_df['School Year'].apply(
            lambda x: int(x.split('-')[0])
        )
        self.grad_df['Year'] = self.grad_df['School Year'].apply(
            lambda x: int(x.split('-')[0])
        )

        # Flag COVID years
        self.sol_df['COVID Period'] = self.sol_df['Year'].apply(
            lambda y: 'Pre-COVID' if y < 2020 else ('During' if y <= 2021 else 'Recovery')
        )
        print("  ✓ Data cleaned and standardized")

    # ── 2. DESCRIPTIVE ANALYTICS ───────────────────────────────────────────────

    def descriptive_analysis(self):
        """Generate descriptive statistics for Henrico County."""
        print("\n" + "=" * 70)
        print("  PHASE 2: DESCRIPTIVE ANALYTICS")
        print("=" * 70)

        henrico = self.sol_df[
            (self.sol_df['Division Name'] == 'Henrico County') &
            (self.sol_df['Demographic Group'] == 'All Students')
        ]

        # Overall trends by subject
        subject_trends = henrico.groupby(['School Year', 'Subject'])['Pass Rate (%)'].mean().reset_index()
        subject_trends_pivot = subject_trends.pivot(index='School Year', columns='Subject', values='Pass Rate (%)')

        print("\n  Henrico County SOL Pass Rates by Subject (All Students):")
        print("  " + "-" * 66)
        print(subject_trends_pivot.round(1).to_string())

        # Summary statistics
        latest_year = henrico['School Year'].max()
        latest = henrico[henrico['School Year'] == latest_year]

        self.results['henrico_latest_avg'] = latest['Pass Rate (%)'].mean()
        self.results['henrico_subject_trends'] = subject_trends_pivot.to_dict()

        print(f"\n  Latest Year ({latest_year}) Henrico Average Pass Rate: "
              f"{self.results['henrico_latest_avg']:.1f}%")

        return self

    # ── 3. COMPARATIVE ANALYSIS ────────────────────────────────────────────────

    def comparative_analysis(self):
        """Compare Henrico to peer divisions and state."""
        print("\n" + "=" * 70)
        print("  PHASE 3: COMPARATIVE ANALYSIS (Regional Benchmarking)")
        print("=" * 70)

        all_students = self.sol_df[self.sol_df['Demographic Group'] == 'All Students']

        # Division comparison for latest year
        latest_year = all_students['School Year'].max()
        latest = all_students[all_students['School Year'] == latest_year]

        division_avg = latest.groupby('Division Name')['Pass Rate (%)'].mean().sort_values(ascending=False)

        print(f"\n  Division Comparison - Average Pass Rate ({latest_year}):")
        print("  " + "-" * 45)
        for div, rate in division_avg.items():
            marker = " ◄ HENRICO" if div == 'Henrico County' else ""
            print(f"    {div:<25} {rate:6.1f}%{marker}")

        # Henrico vs State gap over time
        henrico_vs_state = all_students[
            all_students['Division Name'].isin(['Henrico County', 'State Total'])
        ].groupby(['School Year', 'Division Name'])['Pass Rate (%)'].mean().unstack()

        henrico_vs_state['Gap'] = henrico_vs_state['Henrico County'] - henrico_vs_state['State Total']

        print("\n  Henrico County vs State Average (Gap in pp):")
        print("  " + "-" * 55)
        for year, row in henrico_vs_state.iterrows():
            print(f"    {year}:  Henrico {row['Henrico County']:5.1f}%  |  "
                  f"State {row['State Total']:5.1f}%  |  Gap: {row['Gap']:+.1f}")

        self.results['division_comparison'] = division_avg.to_dict()
        self.results['henrico_state_gap'] = henrico_vs_state['Gap'].to_dict()

        return self

    # ── 4. EQUITY/ACHIEVEMENT GAP ANALYSIS ─────────────────────────────────────

    def equity_analysis(self):
        """Analyze achievement gaps across demographic groups."""
        print("\n" + "=" * 70)
        print("  PHASE 4: EQUITY & ACHIEVEMENT GAP ANALYSIS")
        print("=" * 70)

        henrico = self.sol_df[self.sol_df['Division Name'] == 'Henrico County']
        latest_year = henrico['School Year'].max()
        latest = henrico[henrico['School Year'] == latest_year]

        # Demographic gaps
        demo_avg = latest.groupby('Demographic Group')['Pass Rate (%)'].mean().sort_values(ascending=False)
        all_avg = demo_avg.get('All Students', demo_avg.mean())

        print(f"\n  Achievement Gaps - Henrico County ({latest_year}):")
        print("  " + "-" * 55)
        print(f"  {'Demographic Group':<40} {'Rate':>6}  {'Gap':>6}")
        print("  " + "-" * 55)
        for demo, rate in demo_avg.items():
            gap = rate - all_avg
            flag = " ⚠" if gap < -10 else ""
            print(f"    {demo:<38} {rate:5.1f}%  {gap:+5.1f}{flag}")

        # Track gaps over time for key groups
        gap_groups = ['White', 'Black', 'Hispanic', 'Economically Disadvantaged']
        gap_tracking = {}

        for group in gap_groups:
            group_data = henrico[henrico['Demographic Group'] == group].groupby('School Year')['Pass Rate (%)'].mean()
            all_data = henrico[henrico['Demographic Group'] == 'All Students'].groupby('School Year')['Pass Rate (%)'].mean()
            gap_tracking[group] = (group_data - all_data).to_dict()

        self.results['equity_gaps'] = {demo: round(rate - all_avg, 1) for demo, rate in demo_avg.items()}
        self.results['gap_trends'] = gap_tracking

        # Identify groups needing intervention
        at_risk = {k: v for k, v in self.results['equity_gaps'].items() if v < -10}
        print(f"\n  ⚠ Groups requiring targeted intervention (gap > 10pp):")
        for group, gap in at_risk.items():
            print(f"    • {group}: {gap:+.1f} pp below average")

        return self

    # ── 5. COVID IMPACT ANALYSIS ───────────────────────────────────────────────

    def covid_impact_analysis(self):
        """Analyze learning loss and recovery from COVID-19."""
        print("\n" + "=" * 70)
        print("  PHASE 5: COVID-19 IMPACT & RECOVERY ANALYSIS")
        print("=" * 70)

        henrico_all = self.sol_df[
            (self.sol_df['Division Name'] == 'Henrico County') &
            (self.sol_df['Demographic Group'] == 'All Students')
        ]

        # Pre-COVID baseline (2018-2019)
        pre_covid = henrico_all[henrico_all['School Year'] == '2018-2019']
        baseline = pre_covid.groupby('Subject')['Pass Rate (%)'].mean()

        # Post-COVID by year
        print("\n  Henrico County - COVID Impact by Subject:")
        print("  " + "-" * 70)
        print(f"  {'Subject':<25} {'Pre-COVID':>10} {'2020-21':>10} {'2021-22':>10} "
              f"{'2022-23':>10} {'2023-24':>10}")
        print("  " + "-" * 70)

        recovery_data = {}
        for subject in baseline.index:
            pre = baseline[subject]
            row = f"    {subject:<23} {pre:8.1f}%"
            recovery_data[subject] = {'baseline': round(pre, 1)}

            for year in ['2020-2021', '2021-2022', '2022-2023', '2023-2024']:
                year_data = henrico_all[
                    (henrico_all['School Year'] == year) &
                    (henrico_all['Subject'] == subject)
                ]['Pass Rate (%)'].mean()
                change = year_data - pre
                row += f" {year_data:8.1f}%"
                recovery_data[subject][year] = round(year_data, 1)

            print(row)

        # Recovery index (latest year vs pre-COVID)
        print("\n  Recovery Index (0% = no recovery, 100% = full recovery):")
        for subject in baseline.index:
            pre = recovery_data[subject]['baseline']
            during = recovery_data[subject].get('2020-2021', pre)
            latest = recovery_data[subject].get('2023-2024', pre)
            loss = during - pre
            if loss != 0:
                recovery_pct = min(100, max(0, ((latest - during) / abs(loss)) * 100))
            else:
                recovery_pct = 100
            status = "✅ Recovered" if recovery_pct >= 90 else "🔄 Recovering" if recovery_pct >= 50 else "⚠ Needs Attention"
            print(f"    {subject:<25} {recovery_pct:5.1f}%  {status}")

        self.results['covid_recovery'] = recovery_data
        return self

    # ── 6. STATISTICAL MODELING ────────────────────────────────────────────────

    def statistical_analysis(self):
        """Run statistical tests and predictive models."""
        print("\n" + "=" * 70)
        print("  PHASE 6: STATISTICAL ANALYSIS & MODELING")
        print("=" * 70)

        henrico = self.sol_df[self.sol_df['Division Name'] == 'Henrico County']

        # 6a. T-test: Pre-COVID vs Post-COVID pass rates
        pre = henrico[henrico['Year'] < 2020]['Pass Rate (%)']
        post = henrico[henrico['Year'] >= 2020]['Pass Rate (%)']
        t_stat, p_value = stats.ttest_ind(pre, post)
        cohens_d = (pre.mean() - post.mean()) / np.sqrt((pre.std()**2 + post.std()**2) / 2)

        print(f"\n  6a. T-Test: Pre-COVID vs Post-COVID Pass Rates")
        print(f"      Pre-COVID Mean:  {pre.mean():.2f}%")
        print(f"      Post-COVID Mean: {post.mean():.2f}%")
        print(f"      t-statistic:     {t_stat:.4f}")
        print(f"      p-value:         {p_value:.6f}")
        print(f"      Cohen's d:       {cohens_d:.3f}")
        print(f"      Significance:    {'YES (p < 0.05)' if p_value < 0.05 else 'NO (p >= 0.05)'}")

        # 6b. ANOVA: Pass rates across demographic groups
        groups = []
        demo_names = ['White', 'Black', 'Hispanic', 'Asian', 'Economically Disadvantaged']
        for demo in demo_names:
            group = henrico[henrico['Demographic Group'] == demo]['Pass Rate (%)'].values
            groups.append(group)

        f_stat, anova_p = stats.f_oneway(*groups)
        print(f"\n  6b. One-Way ANOVA: Pass Rates Across Demographics")
        print(f"      F-statistic:  {f_stat:.4f}")
        print(f"      p-value:      {anova_p:.6f}")
        print(f"      Significance: {'YES - significant differences exist' if anova_p < 0.05 else 'NO'}")

        # 6c. Correlation: Economically Disadvantaged % vs Pass Rate
        merged = pd.merge(
            henrico[henrico['Demographic Group'] == 'All Students'].groupby('School Year')['Pass Rate (%)'].mean().reset_index(),
            self.enroll_df[self.enroll_df['Division Name'] == 'Henrico County'][['School Year', 'Pct Economically Disadvantaged']],
            on='School Year'
        )
        if len(merged) > 2:
            corr, corr_p = stats.pearsonr(merged['Pct Economically Disadvantaged'], merged['Pass Rate (%)'])
            print(f"\n  6c. Correlation: Econ. Disadvantaged % vs Pass Rate")
            print(f"      Pearson r:    {corr:.4f}")
            print(f"      p-value:      {corr_p:.6f}")
            print(f"      Interpretation: {'Strong negative' if corr < -0.5 else 'Moderate' if abs(corr) > 0.3 else 'Weak'} correlation")

        # 6d. Linear regression for trend projection
        from sklearn.linear_model import LinearRegression

        henrico_trend = henrico[
            (henrico['Demographic Group'] == 'All Students')
        ].groupby('Year')['Pass Rate (%)'].mean().reset_index()

        X = henrico_trend['Year'].values.reshape(-1, 1)
        y = henrico_trend['Pass Rate (%)'].values

        model = LinearRegression()
        model.fit(X, y)
        r_squared = model.score(X, y)

        # Project 2025 and 2026
        future_years = np.array([[2025], [2026]])
        projections = model.predict(future_years)

        print(f"\n  6d. Trend Projection (Linear Regression)")
        print(f"      R² Score:       {r_squared:.4f}")
        print(f"      Slope:          {model.coef_[0]:.3f} pp/year")
        print(f"      Projected 2025: {projections[0]:.1f}%")
        print(f"      Projected 2026: {projections[1]:.1f}%")

        self.results['stats'] = {
            'ttest_p': round(p_value, 6),
            'cohens_d': round(cohens_d, 3),
            'anova_f': round(f_stat, 4),
            'anova_p': round(anova_p, 6),
            'r_squared': round(r_squared, 4),
            'projected_2025': round(projections[0], 1),
            'projected_2026': round(projections[1], 1),
        }

        return self

    # ── 7. GENERATE REPORTS ────────────────────────────────────────────────────

    def generate_reports(self):
        """Export analysis results."""
        print("\n" + "=" * 70)
        print("  PHASE 7: GENERATING REPORTS")
        print("=" * 70)

        # Save results JSON
        with open(os.path.join(REPORTS_DIR, 'analysis_results.json'), 'w') as f:
            json.dump(self.results, f, indent=2, default=str)
        print("  ✓ analysis_results.json")

        # Save Henrico-focused summary
        henrico_summary = self.sol_df[
            (self.sol_df['Division Name'] == 'Henrico County') &
            (self.sol_df['Demographic Group'] == 'All Students')
        ].groupby(['School Year', 'Subject'])['Pass Rate (%)'].mean().reset_index()
        henrico_summary.to_csv(os.path.join(REPORTS_DIR, 'henrico_sol_summary.csv'), index=False)
        print("  ✓ henrico_sol_summary.csv")

        # Save equity gap report
        latest_year = self.sol_df['School Year'].max()
        equity_report = self.sol_df[
            (self.sol_df['Division Name'] == 'Henrico County') &
            (self.sol_df['School Year'] == latest_year)
        ].groupby(['Subject', 'Demographic Group'])['Pass Rate (%)'].mean().reset_index()
        equity_report.to_csv(os.path.join(REPORTS_DIR, 'henrico_equity_report.csv'), index=False)
        print("  ✓ henrico_equity_report.csv")

        # Save comparison report
        comparison = self.sol_df[
            self.sol_df['Demographic Group'] == 'All Students'
        ].groupby(['School Year', 'Division Name'])['Pass Rate (%)'].mean().reset_index()
        comparison.to_csv(os.path.join(REPORTS_DIR, 'division_comparison.csv'), index=False)
        print("  ✓ division_comparison.csv")

        return self

    # ── RUN FULL PIPELINE ──────────────────────────────────────────────────────

    def run(self):
        """Execute the complete analysis pipeline."""
        print("\n" + "╔" + "═" * 68 + "╗")
        print("║  HENRICO COUNTY EDUCATION DATA ANALYTICS PIPELINE" + " " * 17 + "║")
        print("║  Virginia SOL Performance Analysis" + " " * 33 + "║")
        print("╚" + "═" * 68 + "╝")

        self.load_data()
        self.descriptive_analysis()
        self.comparative_analysis()
        self.equity_analysis()
        self.covid_impact_analysis()
        self.statistical_analysis()
        self.generate_reports()

        print("\n" + "=" * 70)
        print("  ✅ PIPELINE COMPLETE")
        print("=" * 70)
        print(f"\n  Reports saved to: {os.path.abspath(REPORTS_DIR)}")
        print("  Next: Run visualizations with `python src/create_visualizations.py`")

        return self


if __name__ == '__main__':
    pipeline = SOLAnalysisPipeline()
    pipeline.run()
