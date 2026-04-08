"""
Henrico County Education Analytics - Visualizations
=====================================================
Publication-quality charts for SOL performance analysis.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
from scipy import stats
import os

# ── Style Configuration ────────────────────────────────────────────────────────
sns.set_theme(style="whitegrid", font_scale=1.1)
plt.rcParams.update({
    'figure.facecolor': 'white',
    'axes.facecolor': '#FAFAFA',
    'font.family': 'sans-serif',
    'figure.dpi': 150,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.3,
})

HENRICO_BLUE = '#003366'
STATE_GRAY = '#888888'
COLORS = {
    'Henrico County': '#003366',
    'Richmond City': '#CC3333',
    'Chesterfield County': '#2E8B57',
    'Hanover County': '#FF8C00',
    'Fairfax County': '#6A5ACD',
    'State Total': '#888888',
}
SUBJECT_COLORS = ['#003366', '#CC3333', '#2E8B57', '#FF8C00', '#6A5ACD']

BASE_DIR = os.path.join(os.path.dirname(__file__), '..')
DATA_DIR = os.path.join(BASE_DIR, 'data')
VIZ_DIR = os.path.join(BASE_DIR, 'visualizations')
REPORTS_DIR = os.path.join(BASE_DIR, 'reports')
os.makedirs(VIZ_DIR, exist_ok=True)


def load_data():
    sol = pd.read_csv(os.path.join(DATA_DIR, 'sol_pass_rates.csv'))
    enroll = pd.read_csv(os.path.join(DATA_DIR, 'enrollment_demographics.csv'))
    grad = pd.read_csv(os.path.join(DATA_DIR, 'graduation_dropout_rates.csv'))
    sol['Year'] = sol['School Year'].apply(lambda x: int(x.split('-')[0]))
    enroll['Year'] = enroll['School Year'].apply(lambda x: int(x.split('-')[0]))
    grad['Year'] = grad['School Year'].apply(lambda x: int(x.split('-')[0]))
    return sol, enroll, grad


# ═══════════════════════════════════════════════════════════════════════════════
# CHART 1: Henrico SOL Trends by Subject (Multi-Year Line Chart)
# ═══════════════════════════════════════════════════════════════════════════════

def chart_henrico_subject_trends(sol):
    henrico = sol[
        (sol['Division Name'] == 'Henrico County') &
        (sol['Demographic Group'] == 'All Students')
    ].groupby(['School Year', 'Year', 'Subject'])['Pass Rate (%)'].mean().reset_index()

    fig, ax = plt.subplots(figsize=(14, 7))

    for i, subject in enumerate(henrico['Subject'].unique()):
        subj_data = henrico[henrico['Subject'] == subject].sort_values('Year')
        ax.plot(subj_data['School Year'], subj_data['Pass Rate (%)'],
                marker='o', linewidth=2.5, markersize=7,
                color=SUBJECT_COLORS[i % len(SUBJECT_COLORS)], label=subject)

    # COVID annotation
    ax.axvspan(3.5, 5.5, alpha=0.08, color='red')
    ax.annotate('COVID-19\nImpact', xy=(4, ax.get_ylim()[0] + 3),
                fontsize=9, color='red', alpha=0.7, ha='center',
                fontweight='bold')

    ax.set_title('Henrico County SOL Pass Rates by Subject (2015-2024)',
                 fontsize=16, fontweight='bold', pad=15)
    ax.set_xlabel('School Year', fontsize=12)
    ax.set_ylabel('Pass Rate (%)', fontsize=12)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=10)
    ax.tick_params(axis='x', rotation=45)
    ax.set_ylim(50, 100)
    plt.tight_layout()
    fig.savefig(os.path.join(VIZ_DIR, '01_henrico_subject_trends.png'))
    plt.close()
    print("  ✓ 01_henrico_subject_trends.png")


# ═══════════════════════════════════════════════════════════════════════════════
# CHART 2: Regional Division Comparison (Grouped Bar Chart)
# ═══════════════════════════════════════════════════════════════════════════════

def chart_division_comparison(sol):
    latest = sol['School Year'].max()
    data = sol[
        (sol['School Year'] == latest) &
        (sol['Demographic Group'] == 'All Students')
    ].groupby(['Division Name', 'Subject'])['Pass Rate (%)'].mean().reset_index()

    fig, ax = plt.subplots(figsize=(14, 7))

    divisions = sorted(data['Division Name'].unique())
    subjects = data['Subject'].unique()
    x = np.arange(len(divisions))
    width = 0.15

    for i, subject in enumerate(subjects):
        vals = [data[(data['Division Name'] == d) & (data['Subject'] == subject)]['Pass Rate (%)'].values[0]
                for d in divisions]
        bars = ax.bar(x + i * width, vals, width, label=subject,
                      color=SUBJECT_COLORS[i % len(SUBJECT_COLORS)], alpha=0.85)

    ax.set_title(f'SOL Pass Rates by Division and Subject ({latest})',
                 fontsize=16, fontweight='bold', pad=15)
    ax.set_xticks(x + width * 2)
    ax.set_xticklabels(divisions, rotation=30, ha='right')
    ax.set_ylabel('Pass Rate (%)', fontsize=12)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=9)
    ax.set_ylim(40, 100)

    # Highlight Henrico
    henrico_idx = divisions.index('Henrico County') if 'Henrico County' in divisions else -1
    if henrico_idx >= 0:
        ax.axvspan(henrico_idx - 0.3, henrico_idx + width * 5 + 0.3,
                   alpha=0.06, color=HENRICO_BLUE)

    plt.tight_layout()
    fig.savefig(os.path.join(VIZ_DIR, '02_division_comparison.png'))
    plt.close()
    print("  ✓ 02_division_comparison.png")


# ═══════════════════════════════════════════════════════════════════════════════
# CHART 3: Equity Achievement Gap Analysis (Horizontal Bar)
# ═══════════════════════════════════════════════════════════════════════════════

def chart_equity_gaps(sol):
    latest = sol['School Year'].max()
    henrico = sol[
        (sol['Division Name'] == 'Henrico County') &
        (sol['School Year'] == latest)
    ]

    demo_avg = henrico.groupby('Demographic Group')['Pass Rate (%)'].mean().sort_values()
    all_avg = demo_avg.get('All Students', demo_avg.mean())
    gaps = (demo_avg - all_avg).drop('All Students', errors='ignore')

    fig, ax = plt.subplots(figsize=(12, 8))
    colors = ['#CC3333' if g < 0 else '#2E8B57' for g in gaps.values]
    bars = ax.barh(gaps.index, gaps.values, color=colors, alpha=0.85, height=0.6)

    ax.axvline(x=0, color='black', linewidth=1)
    ax.set_title(f'Henrico County Achievement Gaps by Demographic ({latest})\n'
                 f'(Percentage Points vs All Students Average: {all_avg:.1f}%)',
                 fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('Gap (Percentage Points)', fontsize=12)

    for bar, val in zip(bars, gaps.values):
        ax.text(val + (0.5 if val >= 0 else -0.5), bar.get_y() + bar.get_height() / 2,
                f'{val:+.1f}', ha='left' if val >= 0 else 'right',
                va='center', fontweight='bold', fontsize=10)

    plt.tight_layout()
    fig.savefig(os.path.join(VIZ_DIR, '03_equity_achievement_gaps.png'))
    plt.close()
    print("  ✓ 03_equity_achievement_gaps.png")


# ═══════════════════════════════════════════════════════════════════════════════
# CHART 4: COVID Impact & Recovery Heatmap
# ═══════════════════════════════════════════════════════════════════════════════

def chart_covid_heatmap(sol):
    henrico = sol[
        (sol['Division Name'] == 'Henrico County') &
        (sol['Demographic Group'] == 'All Students')
    ]

    pivot = henrico.groupby(['Subject', 'School Year'])['Pass Rate (%)'].mean().reset_index()
    heatmap_data = pivot.pivot(index='Subject', columns='School Year', values='Pass Rate (%)')

    # Calculate change from 2018-2019 baseline
    baseline_col = '2018-2019'
    if baseline_col in heatmap_data.columns:
        change_data = heatmap_data.subtract(heatmap_data[baseline_col], axis=0)
        change_data = change_data.drop(columns=[c for c in change_data.columns if int(c[:4]) < 2020], errors='ignore')
    else:
        change_data = heatmap_data

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 6))

    # Raw pass rates
    sns.heatmap(heatmap_data, annot=True, fmt='.1f', cmap='RdYlGn',
                center=75, ax=ax1, linewidths=0.5, cbar_kws={'label': 'Pass Rate (%)'})
    ax1.set_title('SOL Pass Rates Over Time', fontsize=13, fontweight='bold')
    ax1.set_ylabel('')
    ax1.tick_params(axis='x', rotation=45)

    # Change from pre-COVID baseline
    sns.heatmap(change_data, annot=True, fmt='+.1f', cmap='RdBu',
                center=0, ax=ax2, linewidths=0.5, cbar_kws={'label': 'Change from Pre-COVID (pp)'})
    ax2.set_title('Change from 2018-2019 Baseline', fontsize=13, fontweight='bold')
    ax2.set_ylabel('')
    ax2.tick_params(axis='x', rotation=45)

    fig.suptitle('Henrico County - COVID-19 Impact on SOL Performance',
                 fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    fig.savefig(os.path.join(VIZ_DIR, '04_covid_impact_heatmap.png'))
    plt.close()
    print("  ✓ 04_covid_impact_heatmap.png")


# ═══════════════════════════════════════════════════════════════════════════════
# CHART 5: Achievement Gap Trends Over Time (Line Chart)
# ═══════════════════════════════════════════════════════════════════════════════

def chart_gap_trends(sol):
    henrico = sol[sol['Division Name'] == 'Henrico County']
    all_avg = henrico[henrico['Demographic Group'] == 'All Students'].groupby('School Year')['Pass Rate (%)'].mean()

    demo_groups = ['Black', 'Hispanic', 'Economically Disadvantaged', 'Students with Disabilities']
    demo_colors = ['#CC3333', '#FF8C00', '#6A5ACD', '#2E8B57']

    fig, ax = plt.subplots(figsize=(14, 7))
    ax.axhline(y=0, color='black', linewidth=1, linestyle='-', alpha=0.3)

    for demo, color in zip(demo_groups, demo_colors):
        group_avg = henrico[henrico['Demographic Group'] == demo].groupby('School Year')['Pass Rate (%)'].mean()
        gap = group_avg - all_avg
        ax.plot(gap.index, gap.values, marker='o', linewidth=2.5, markersize=7,
                color=color, label=demo)

    ax.axvspan(3.5, 5.5, alpha=0.08, color='red')
    ax.set_title('Henrico County: Achievement Gap Trends Over Time\n'
                 '(Gap vs All Students Average)',
                 fontsize=15, fontweight='bold', pad=15)
    ax.set_xlabel('School Year', fontsize=12)
    ax.set_ylabel('Gap (Percentage Points)', fontsize=12)
    ax.legend(loc='lower left', fontsize=10)
    ax.tick_params(axis='x', rotation=45)
    plt.tight_layout()
    fig.savefig(os.path.join(VIZ_DIR, '05_gap_trends.png'))
    plt.close()
    print("  ✓ 05_gap_trends.png")


# ═══════════════════════════════════════════════════════════════════════════════
# CHART 6: Henrico vs State Trend with Projection
# ═══════════════════════════════════════════════════════════════════════════════

def chart_henrico_vs_state_projection(sol):
    from sklearn.linear_model import LinearRegression

    fig, ax = plt.subplots(figsize=(14, 7))

    for div_name, color, style in [('Henrico County', HENRICO_BLUE, '-'),
                                     ('State Total', STATE_GRAY, '--')]:
        data = sol[
            (sol['Division Name'] == div_name) &
            (sol['Demographic Group'] == 'All Students')
        ].groupby(['School Year', 'Year'])['Pass Rate (%)'].mean().reset_index().sort_values('Year')

        ax.plot(data['School Year'], data['Pass Rate (%)'],
                marker='o', linewidth=2.5, markersize=8,
                color=color, linestyle=style, label=div_name)

        # Projection
        model = LinearRegression()
        X = data['Year'].values.reshape(-1, 1)
        y = data['Pass Rate (%)'].values
        model.fit(X, y)

        future_years = [2025, 2026]
        future_labels = ['2025-2026 (proj)', '2026-2027 (proj)']
        projections = model.predict(np.array(future_years).reshape(-1, 1))

        for fy, fl, fp in zip(future_years, future_labels, projections):
            ax.plot(fl, fp, marker='*', markersize=15, color=color, alpha=0.5)

    ax.axvspan(3.5, 5.5, alpha=0.08, color='red')
    ax.annotate('COVID-19', xy=(4.5, ax.get_ylim()[0] + 2), fontsize=9,
                color='red', alpha=0.6, ha='center', fontweight='bold')

    ax.set_title('Henrico County vs Virginia State Average\n'
                 'SOL Pass Rates with 2-Year Projection',
                 fontsize=15, fontweight='bold', pad=15)
    ax.set_xlabel('School Year', fontsize=12)
    ax.set_ylabel('Average Pass Rate (%)', fontsize=12)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.legend(fontsize=12)
    ax.tick_params(axis='x', rotation=45)
    ax.set_ylim(55, 95)
    plt.tight_layout()
    fig.savefig(os.path.join(VIZ_DIR, '06_henrico_vs_state_projection.png'))
    plt.close()
    print("  ✓ 06_henrico_vs_state_projection.png")


# ═══════════════════════════════════════════════════════════════════════════════
# CHART 7: Graduation Rate Comparison
# ═══════════════════════════════════════════════════════════════════════════════

def chart_graduation_comparison(grad):
    fig, ax = plt.subplots(figsize=(14, 7))

    for div_name in grad['Division Name'].unique():
        data = grad[grad['Division Name'] == div_name].sort_values('Year')
        color = COLORS.get(div_name, '#999')
        style = '--' if div_name == 'State Total' else '-'
        lw = 3 if div_name == 'Henrico County' else 2
        ax.plot(data['School Year'], data['On-Time Graduation Rate (%)'],
                marker='o', linewidth=lw, color=color, linestyle=style,
                label=div_name, markersize=7 if div_name == 'Henrico County' else 5)

    ax.set_title('On-Time Graduation Rates by Division',
                 fontsize=16, fontweight='bold', pad=15)
    ax.set_xlabel('School Year', fontsize=12)
    ax.set_ylabel('Graduation Rate (%)', fontsize=12)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left')
    ax.tick_params(axis='x', rotation=45)
    ax.set_ylim(70, 100)
    plt.tight_layout()
    fig.savefig(os.path.join(VIZ_DIR, '07_graduation_comparison.png'))
    plt.close()
    print("  ✓ 07_graduation_comparison.png")


# ═══════════════════════════════════════════════════════════════════════════════
# CHART 8: Subject Performance Distribution (Box Plot)
# ═══════════════════════════════════════════════════════════════════════════════

def chart_subject_distribution(sol):
    latest = sol['School Year'].max()
    henrico = sol[
        (sol['Division Name'] == 'Henrico County') &
        (sol['School Year'] == latest)
    ]

    fig, ax = plt.subplots(figsize=(12, 7))
    subjects = henrico['Subject'].unique()

    bp = ax.boxplot(
        [henrico[henrico['Subject'] == s]['Pass Rate (%)'].values for s in subjects],
        labels=subjects, patch_artist=True, widths=0.6
    )

    for patch, color in zip(bp['boxes'], SUBJECT_COLORS):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    for median in bp['medians']:
        median.set(color='black', linewidth=2)

    ax.set_title(f'Henrico County - Pass Rate Distribution by Subject ({latest})\n'
                 f'(Across All Demographics and Grade Levels)',
                 fontsize=14, fontweight='bold', pad=15)
    ax.set_ylabel('Pass Rate (%)', fontsize=12)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.tick_params(axis='x', rotation=20)
    plt.tight_layout()
    fig.savefig(os.path.join(VIZ_DIR, '08_subject_distribution.png'))
    plt.close()
    print("  ✓ 08_subject_distribution.png")


# ═══════════════════════════════════════════════════════════════════════════════
# CHART 9: Math Deep-Dive by Grade Level
# ═══════════════════════════════════════════════════════════════════════════════

def chart_math_by_grade(sol):
    henrico_math = sol[
        (sol['Division Name'] == 'Henrico County') &
        (sol['Subject'] == 'Mathematics') &
        (sol['Demographic Group'] == 'All Students')
    ]

    pivot = henrico_math.groupby(['School Year', 'Grade/Course'])['Pass Rate (%)'].mean().reset_index()
    heatmap = pivot.pivot(index='Grade/Course', columns='School Year', values='Pass Rate (%)')

    fig, ax = plt.subplots(figsize=(14, 7))
    sns.heatmap(heatmap, annot=True, fmt='.1f', cmap='RdYlGn',
                center=75, linewidths=0.5, ax=ax,
                cbar_kws={'label': 'Pass Rate (%)'})

    ax.set_title('Henrico County - Mathematics Pass Rates by Grade Level',
                 fontsize=15, fontweight='bold', pad=15)
    ax.set_ylabel('Grade Level', fontsize=12)
    ax.set_xlabel('School Year', fontsize=12)
    ax.tick_params(axis='x', rotation=45)
    plt.tight_layout()
    fig.savefig(os.path.join(VIZ_DIR, '09_math_by_grade_heatmap.png'))
    plt.close()
    print("  ✓ 09_math_by_grade_heatmap.png")


# ═══════════════════════════════════════════════════════════════════════════════
# CHART 10: Executive Summary Dashboard
# ═══════════════════════════════════════════════════════════════════════════════

def chart_executive_dashboard(sol, grad):
    latest = sol['School Year'].max()
    henrico_all = sol[
        (sol['Division Name'] == 'Henrico County') &
        (sol['Demographic Group'] == 'All Students')
    ]
    state_all = sol[
        (sol['Division Name'] == 'State Total') &
        (sol['Demographic Group'] == 'All Students')
    ]

    fig = plt.figure(figsize=(18, 12))
    fig.suptitle(f'Henrico County Public Schools\nSOL Performance Executive Summary — {latest}',
                 fontsize=18, fontweight='bold', y=0.98)

    # KPI Cards (top row)
    henrico_avg = henrico_all[henrico_all['School Year'] == latest]['Pass Rate (%)'].mean()
    state_avg = state_all[state_all['School Year'] == latest]['Pass Rate (%)'].mean()
    prev_year = sorted(sol['School Year'].unique())[-2]
    henrico_prev = henrico_all[henrico_all['School Year'] == prev_year]['Pass Rate (%)'].mean()
    grad_rate = grad[(grad['Division Name'] == 'Henrico County') &
                     (grad['School Year'] == latest)]['On-Time Graduation Rate (%)'].values

    kpis = [
        (f'{henrico_avg:.1f}%', 'Overall Pass Rate', HENRICO_BLUE),
        (f'{state_avg:.1f}%', 'State Average', STATE_GRAY),
        (f'{henrico_avg - state_avg:+.1f}pp', 'vs State', '#2E8B57' if henrico_avg > state_avg else '#CC3333'),
        (f'{henrico_avg - henrico_prev:+.1f}pp', 'YoY Change', '#2E8B57' if henrico_avg > henrico_prev else '#CC3333'),
    ]

    for i, (value, label, color) in enumerate(kpis):
        ax = fig.add_subplot(4, 4, i + 1)
        ax.text(0.5, 0.55, value, transform=ax.transAxes, fontsize=28,
                fontweight='bold', ha='center', va='center', color=color)
        ax.text(0.5, 0.15, label, transform=ax.transAxes, fontsize=11,
                ha='center', va='center', color='gray')
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.axis('off')
        ax.patch.set_facecolor('#F5F5F5')
        ax.patch.set_alpha(0.5)

    # Trend chart (bottom left)
    ax2 = fig.add_subplot(2, 2, 3)
    for div, color, ls in [('Henrico County', HENRICO_BLUE, '-'), ('State Total', STATE_GRAY, '--')]:
        d = sol[(sol['Division Name'] == div) & (sol['Demographic Group'] == 'All Students')]
        trend = d.groupby('School Year')['Pass Rate (%)'].mean()
        ax2.plot(trend.index, trend.values, marker='o', color=color, linestyle=ls, label=div, linewidth=2)
    ax2.set_title('Pass Rate Trend', fontweight='bold')
    ax2.legend(fontsize=9)
    ax2.tick_params(axis='x', rotation=45)
    ax2.set_ylim(55, 95)

    # Subject bars (bottom right)
    ax3 = fig.add_subplot(2, 2, 4)
    subj = henrico_all[henrico_all['School Year'] == latest].groupby('Subject')['Pass Rate (%)'].mean().sort_values()
    bars = ax3.barh(subj.index, subj.values, color=HENRICO_BLUE, alpha=0.85)
    ax3.set_title(f'Pass Rate by Subject ({latest})', fontweight='bold')
    ax3.set_xlim(50, 100)
    for bar, val in zip(bars, subj.values):
        ax3.text(val + 0.5, bar.get_y() + bar.get_height() / 2,
                 f'{val:.1f}%', va='center', fontsize=10, fontweight='bold')

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(os.path.join(VIZ_DIR, '10_executive_dashboard.png'))
    plt.close()
    print("  ✓ 10_executive_dashboard.png")


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    print("\n" + "=" * 60)
    print("  GENERATING VISUALIZATIONS")
    print("=" * 60)

    sol, enroll, grad = load_data()

    chart_henrico_subject_trends(sol)
    chart_division_comparison(sol)
    chart_equity_gaps(sol)
    chart_covid_heatmap(sol)
    chart_gap_trends(sol)
    chart_henrico_vs_state_projection(sol)
    chart_graduation_comparison(grad)
    chart_subject_distribution(sol)
    chart_math_by_grade(sol)
    chart_executive_dashboard(sol, grad)

    print(f"\n  All visualizations saved to: {os.path.abspath(VIZ_DIR)}")
    print("  ✅ Done!")


if __name__ == '__main__':
    main()
