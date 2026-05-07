
import pandas as pd
import numpy as np
import os

# Configuration
DATA_FILE = '/Users/vivekvishnoi/Desktop/UIDAI-Project/Data/aadhaar_national_activity_base.csv'
OUTPUT_DIR ='Data/features'

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

def load_clean_data(file_path):
    print("Loading data...")
    df = pd.read_csv(file_path)
    
    # Filter Valid States Only
    initial_rows = len(df)
    df = df[df['is_valid_state'] == True].copy()
    print(f"Filtered invalid states: {initial_rows} -> {len(df)}")
    
    # Ensure Date format
    df['date'] = pd.to_datetime(df['date'])
    
    return df

def task1_national_trends(df):
    print("\n--- TASK 1: National Trends ---")
    
    # Monthly aggregation
    monthly = df.groupby(['year', 'month'])[[
        'total_enrolments', 'total_demo_updates', 'total_bio_updates', 'total_aadhaar_activity'
    ]].sum().reset_index()
    
    # Compute Shares
    monthly['pct_enrolment'] = (monthly['total_enrolments'] / monthly['total_aadhaar_activity']) * 100
    monthly['pct_demo_update'] = (monthly['total_demo_updates'] / monthly['total_aadhaar_activity']) * 100
    monthly['pct_bio_update'] = (monthly['total_bio_updates'] / monthly['total_aadhaar_activity']) * 100
    
    # Compute MoM Growth
    monthly['growth_activity'] = monthly['total_aadhaar_activity'].pct_change() * 100
    
    print(monthly.head(12))
    
    # Save artifacts
    monthly.to_csv(f"{OUTPUT_DIR}/task1_national_trends.csv", index=False)
    return monthly

def task2_state_lifecycle(df):
    print("\n--- TASK 2: State Lifecycle Profiles ---")
    
    # Group by state_canonical
    state_profile = df.groupby('state_canonical')[[
        'total_enrolments', 'total_demo_updates', 'total_bio_updates', 'total_aadhaar_activity'
    ]].sum().reset_index()
    
    # Calculate % Contribution
    state_profile['pct_enrolment'] = (state_profile['total_enrolments'] / state_profile['total_aadhaar_activity']) * 100
    state_profile['pct_demo_update'] = (state_profile['total_demo_updates'] / state_profile['total_aadhaar_activity']) * 100
    state_profile['pct_bio_update'] = (state_profile['total_bio_updates'] / state_profile['total_aadhaar_activity']) * 100
    
    # Classify States
    def classify(row):
        # Thresholds can be adjusted. Assuming >40% is dominant for any single category if others are low
        # Or simple comparative max
        mx = max(row['pct_enrolment'], row['pct_demo_update'], row['pct_bio_update'])
        
        if row['pct_enrolment'] == mx:
            return 'Enrolment-Dominant'
        elif row['pct_bio_update'] == mx:
            return 'Biometric-Intensive'
        elif row['pct_demo_update'] == mx:
            return 'Maintenance-Dominant' # Demographic is general maintenance
        else:
            return 'Balanced'

    state_profile['lifecycle_type'] = state_profile.apply(classify, axis=1)
    
    print(state_profile.sort_values('total_aadhaar_activity', ascending=False).head(10))
    state_profile.to_csv(f"{OUTPUT_DIR}/task2_state_lifecycle.csv", index=False)
    return state_profile

def task3_district_maturity(df):
    print("\n--- TASK 3: District Stress & Maturity ---")
    
    # Pre-calculate monthly activity per district to get volatility
    # Group by District+Month first
    monthly_dist = df.groupby(['state_canonical', 'district', 'year', 'month'])['total_aadhaar_activity'].sum().reset_index()
    
    # Calculate Mean & Std Dev (Volatility)
    dist_stats = monthly_dist.groupby(['state_canonical', 'district'])['total_aadhaar_activity'].agg(['mean', 'std']).reset_index()
    dist_stats.rename(columns={'mean': 'avg_monthly_activity', 'std': 'activity_volatility'}, inplace=True)
    
    # Calculate Ratios (on total aggregate)
    total_dist = df.groupby(['state_canonical', 'district'])[[
        'total_enrolments', 'total_demo_updates', 'total_bio_updates'
    ]].sum().reset_index()
    
    dist_features = pd.merge(dist_stats, total_dist, on=['state_canonical', 'district'])
    
    # Feature Engineering
    # Update to Enrolment Ratio
    # Add epsilon to avoid divide by zero
    dist_features['update_enrolment_ratio'] = (dist_features['total_demo_updates'] + dist_features['total_bio_updates']) / (dist_features['total_enrolments'] + 1)
    
    # Biometric Share
    dist_features['bio_share_pct'] = (dist_features['total_bio_updates'] / (dist_features['total_enrolments'] + dist_features['total_demo_updates'] + dist_features['total_bio_updates'] + 1)) * 100
    
    # Stress Score (Magnitude * Volatility normalized roughly)
    # Simple proxy: High Volume + High Volatility = High Stress
    dist_features['stress_score'] = np.log1p(dist_features['avg_monthly_activity']) * np.log1p(dist_features['activity_volatility'])
    
    # Maturity Index (High Update Ratio = Mature)
    # Normalize rank or similar? For now, raw ratio is the signal.
    
    print(dist_features.sort_values('stress_score', ascending=False).head(10))
    dist_features.to_csv(f"{OUTPUT_DIR}/task3_district_maturity.csv", index=False)
    return dist_features

def main():
    df = load_clean_data(DATA_FILE)
    
    task1_national_trends(df)
    task2_state_lifecycle(df)
    task3_district_maturity(df)
    
    print("\nAnalysis Complete. Artifacts saved to 'Data/features/'")

if __name__ == "__main__":
    main()
