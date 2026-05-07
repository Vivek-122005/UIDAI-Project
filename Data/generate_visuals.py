
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

# Configuration
FEATURES_DIR = 'Data/features'
VIZ_DIR = 'Data/visuals'

if not os.path.exists(VIZ_DIR):
    os.makedirs(VIZ_DIR)

# Set Style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_context("talk")
colors = ["#4363d8", "#e6194B", "#3cb44b"] # Blue (Enr), Red (Demo), Green (Bio)

def load_data():
    national = pd.read_csv(f"{FEATURES_DIR}/task1_national_trends.csv")
    state = pd.read_csv(f"{FEATURES_DIR}/task2_state_lifecycle.csv")
    district = pd.read_csv(f"{FEATURES_DIR}/task3_district_maturity.csv")
    return national, state, district

# ---------------------------------------------------------
# SECTION 1: NATIONAL SYSTEM EVOLUTION
# ---------------------------------------------------------

def viz_national_trends(df):
    # 1. Monthly Trend Line
    plt.figure(figsize=(12, 6))
    
    # Create a proper date column for plotting
    df['date_label'] = df['year'].astype(str) + '-' + df['month'].astype(str).str.zfill(2)
    
    plt.plot(df['date_label'], df['total_enrolments'], label='Enrolments', color=colors[0], linewidth=3, marker='o')
    plt.plot(df['date_label'], df['total_demo_updates'], label='Demo Updates', color=colors[1], linewidth=3, marker='o')
    plt.plot(df['date_label'], df['total_bio_updates'], label='Bio Updates', color=colors[2], linewidth=4, marker='o') # Hero line
    
    plt.title("Flagship Trend: The Rise of Biometric Updates (2025)", fontsize=16, fontweight='bold')
    plt.ylabel("Total Monthly Transactions")
    plt.xlabel("Month")
    plt.xticks(rotation=45)
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"{VIZ_DIR}/1_national_lifecycle_trend.png")
    plt.close()

    # 2. Composition Stacked Bar
    plt.figure(figsize=(12, 6))
    
    # Normalize data for 100% stack
    totals = df[['total_enrolments', 'total_demo_updates', 'total_bio_updates']].sum(axis=1)
    enr_pct = df['total_enrolments'] / totals * 100
    demo_pct = df['total_demo_updates'] / totals * 100
    bio_pct = df['total_bio_updates'] / totals * 100
    
    plt.bar(df['date_label'], enr_pct, label='Enrolment', color=colors[0], alpha=0.9)
    plt.bar(df['date_label'], demo_pct, bottom=enr_pct, label='Demo Update', color=colors[1], alpha=0.9)
    plt.bar(df['date_label'], bio_pct, bottom=enr_pct+demo_pct, label='Bio Update', color=colors[2], alpha=0.9)
    
    plt.axhline(y=50, color='gray', linestyle='--', alpha=0.5)
    plt.text(0, 52, "50% Threshold", color='gray')
    
    plt.title("System Evolution: Aadhaar is now a Maintenance Platform", fontsize=16, fontweight='bold')
    plt.ylabel("% Share of Activity")
    plt.xticks(rotation=45)
    plt.legend(loc='upper right', bbox_to_anchor=(1.15, 1))
    plt.tight_layout()
    plt.savefig(f"{VIZ_DIR}/2_monthly_composition.png")
    plt.close()

# ---------------------------------------------------------
# SECTION 2: STATE LIFECYCLE PROFILES
# ---------------------------------------------------------

def viz_state_profiles(df):
    # 3. Heatmap
    # Pivot logic: Index = State, Cols = Type %
    # Sort by Biometric intensity to reveal the belt
    viz_df = df.sort_values('pct_bio_update', ascending=False).set_index('state_canonical')
    heatmap_data = viz_df[['pct_enrolment', 'pct_demo_update', 'pct_bio_update']]
    
    plt.figure(figsize=(10, 14)) # Tall figure for all states
    sns.heatmap(heatmap_data, annot=True, fmt=".1f", cmap="YlGnBu", cbar_kws={'label': '% Share'})
    
    plt.title("State Lifecycle DNA: The Biometric Belt", fontsize=16, fontweight='bold')
    plt.ylabel("")
    plt.tight_layout()
    plt.savefig(f"{VIZ_DIR}/4_state_lifecycle_heatmap.png")
    plt.close()

    # 4. State Typology Scatter
    plt.figure(figsize=(12, 8))
    
    # Calculate ratios
    df['update_enrolment_ratio'] = (df['total_demo_updates'] + df['total_bio_updates']) / (df['total_enrolments'] + 1)
    
    # Clip extreme ratios for visualization if needed, or use Log Scale
    
    sns.scatterplot(
        data=df, 
        x='update_enrolment_ratio', 
        y='pct_bio_update', 
        size='total_aadhaar_activity',
        hue='lifecycle_type',
        sizes=(50, 1000),
        alpha=0.7,
        palette='viridis'
    )
    
    # Annotate Top States
    top_states = df.nlargest(5, 'total_aadhaar_activity')['state_canonical']
    for idx, row in df.iterrows():
        if row['state_canonical'] in top_states.values or row['state_canonical'] == 'WEST BENGAL':
            plt.text(row['update_enrolment_ratio']+0.5, row['pct_bio_update'], row['state_canonical'], fontsize=9)

    plt.xscale('log') # Log scale for ratio typically better
    plt.title("State Typology: Biometric Intensity vs Maintenance Ratio", fontsize=16, fontweight='bold')
    plt.xlabel("Update-to-Enrolment Ratio (Log Scale)")
    plt.ylabel("Biometric Share (%)")
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(f"{VIZ_DIR}/5_state_typology_scatter.png")
    plt.close()

# ---------------------------------------------------------
# SECTION 3: DISTRICT STRESS & RISK
# ---------------------------------------------------------

def viz_district_stress(df):
    # 5. Volatility vs Load Scatter (Finding Hotspots)
    plt.figure(figsize=(12, 8))
    
    # Filter for cleaner viz (remove tiny districts)
    plot_df = df[df['avg_monthly_activity'] > 1000].copy()
    
    sns.scatterplot(
        data=plot_df,
        x='avg_monthly_activity',
        y='activity_volatility',
        hue='stress_score',
        palette='magma_r',
        alpha=0.6,
        size='stress_score',
        sizes=(20, 200)
    )
    
    # Highlight Danger Zone (Top Right)
    plt.axvline(x=plot_df['avg_monthly_activity'].mean() + 2*plot_df['avg_monthly_activity'].std(), color='red', linestyle='--', alpha=0.5)
    plt.axhline(y=plot_df['activity_volatility'].mean() + 2*plot_df['activity_volatility'].std(), color='red', linestyle='--', alpha=0.5)
    plt.text(plot_df['avg_monthly_activity'].max()*0.8, plot_df['activity_volatility'].max()*0.9, "OPERATIONAL\nDANGER ZONE", color='red', fontweight='bold')

    plt.title("District Operations: High Volume + High Unpredictability", fontsize=16, fontweight='bold')
    plt.xlabel("Average Monthly Activity")
    plt.ylabel("Volatility (Std Dev)")
    plt.legend(title='Stress Score', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(f"{VIZ_DIR}/8_district_volatility_load.png")
    plt.close()
    
    # 6. Top 15 Stress Ranking
    top_stress = df.sort_values('stress_score', ascending=False).head(15)
    
    plt.figure(figsize=(12, 8))
    sns.barplot(
        data=top_stress,
        y='district',
        x='stress_score',
        hue='state_canonical',
        dodge=False
    )
    plt.title("Top 15 Districts: Operational Stress Hotspots", fontsize=16, fontweight='bold')
    plt.xlabel("Stress Score (Log-Log Index)")
    plt.ylabel("District")
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(f"{VIZ_DIR}/6_district_stress_ranking.png")
    plt.close()

# ---------------------------------------------------------
# SECTION 4: FRAMEWORK & DECISION SUPPORT
# ---------------------------------------------------------

def viz_district_lifecycle(df):
    # 7. District Lifecycle Maturity Map (Top 40)
    top_dist = df.sort_values('avg_monthly_activity', ascending=False).head(40).copy()
    
    # Calculate shares for display
    total_act = top_dist['total_enrolments'] + top_dist['total_demo_updates'] + top_dist['total_bio_updates'] + 1
    
    heatmap_data = pd.DataFrame({
        'Enrolment %': (top_dist['total_enrolments'] / total_act * 100).round(1),
        'Demographic %': (top_dist['total_demo_updates'] / total_act * 100).round(1),
        'Biometric %': (top_dist['total_bio_updates'] / total_act * 100).round(1)
    }, index=top_dist['district'])
    
    plt.figure(figsize=(10, 14))
    sns.heatmap(heatmap_data, annot=True, fmt=".1f", cmap="YlGnBu", cbar_kws={'label': '% Share'})
    
    plt.title("District Lifecycle Maturity Map (Top 40 Vol)", fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig(f"{VIZ_DIR}/7_district_maturity_map.png")
    plt.close()

def viz_decision_matrix(df):
    # 8. Maturity vs Stress Quadrant (Decision Matrix)
    plt.figure(figsize=(12, 10))
    
    # Filter for cleaner viz (remove tiny districts)
    plot_df = df[df['avg_monthly_activity'] > 500].copy()
    
    # X => Maturity Index (Updates / Enrolments ratio)
    # Using log scale for ratio usually works better visually
    plot_df['maturity_index'] = plot_df['update_enrolment_ratio']
    
    sns.scatterplot(
        data=plot_df,
        x='maturity_index',
        y='stress_score',
        hue='state_canonical',
        size='avg_monthly_activity',
        sizes=(20, 300),
        alpha=0.6,
        palette='tab20',
        legend=False
    )
    
    # Quadrant Lines (Median split)
    mid_x = plot_df['maturity_index'].median()
    mid_y = plot_df['stress_score'].median()
    
    plt.axvline(x=mid_x, color='gray', linestyle='--')
    plt.axhline(y=mid_y, color='gray', linestyle='--')
    
    # Annotate Quadrants
    # Top Right: High Maturity + High Stress
    plt.text(plot_df['maturity_index'].max()*0.8, plot_df['stress_score'].max()*0.9, 
             "INFRASTRUCTURE RISK\n(Mature System, High Load)", 
             color='red', fontweight='bold', ha='right')
    
    # Top Left: Low Maturity + High Stress
    plt.text(plot_df['maturity_index'].min()*1.2, plot_df['stress_score'].max()*0.9, 
             "OUTREACH + INFRA\n(Onboarding Phase, Surgy)", 
             color='orange', fontweight='bold')
             
    # Bottom Right: High Maturity + Low Stress
    plt.text(plot_df['maturity_index'].max()*0.8, plot_df['stress_score'].min()*1.1, 
             "STABLE STATE\n(Maintenance Mode)", 
             color='green', fontweight='bold', ha='right')
             
    # Bottom Left: Low Maturity + Low Stress
    plt.text(plot_df['maturity_index'].min()*1.2, plot_df['stress_score'].min()*1.1, 
             "EMERGING\n(Low Activity)", 
             color='blue', fontweight='bold')

    plt.xscale('log')
    plt.title("Governance Decision Matrix: Maturity vs Stress", fontsize=16, fontweight='bold')
    plt.xlabel("Maturity Index (Update-to-Enrolment Ratio) [Log Scale]")
    plt.ylabel("Operational Stress Score")
    plt.tight_layout()
    plt.savefig(f"{VIZ_DIR}/8_maturity_stress_quadrant.png")
    plt.close()

def main():
    print("Generating visuals...")
    nat, state, dist = load_data()
    
    viz_national_trends(nat)
    print("Generated National Trends")
    
    viz_state_profiles(state)
    print("Generated State Profiles")
    
    viz_district_stress(dist)
    print("Generated District Intelligence")
    
    viz_district_lifecycle(dist)
    viz_decision_matrix(dist)
    print("Generated Decision Framework Artifacts")
    
    print(f"All visuals saved to {VIZ_DIR}")

if __name__ == "__main__":
    main()
