
import pandas as pd
import numpy as np
import os

# Configuration
DATA_DIR = '/Users/vivekvishnoi/Desktop/UIDAI-Project/Data/final'
OUTPUT_FILE = '/Users/vivekvishnoi/Desktop/UIDAI-Project/Data/aadhaar_national_activity_base.csv'

FILES = {
    'enrollment': 'final_enrollment.csv',
    'demographic': 'final_demographic.csv',
    'biometric': 'final_biometric.csv'
}

# State Normalization Mapping
STATE_MAPPING = {
    'ANDAMAN & NICOBAR ISLANDS': 'ANDAMAN AND NICOBAR ISLANDS',
    'CHHATISGARH': 'CHHATTISGARH',
    'DADRA & NAGAR HAVELI': 'DADRA AND NAGAR HAVELI',
    'DADRA AND NAGAR HAVELI AND DAMAN AND DIU': 'DADRA AND NAGAR HAVELI AND DAMAN AND DIU', # Keep standard
    'THE DADRA AND NAGAR HAVELI AND DAMAN AND DIU': 'DADRA AND NAGAR HAVELI AND DAMAN AND DIU',
    'DAMAN & DIU': 'DAMAN AND DIU',
    'JAMMU & KASHMIR': 'JAMMU AND KASHMIR',
    'JAMMU AND KASHMIR': 'JAMMU AND KASHMIR', # Ensure consistency
    'JAMMU AND KASHMIR': 'JAMMU AND KASHMIR',
    'ORISSA': 'ODISHA',
    'PONDICHERRY': 'PUDUCHERRY',
    'TAMILNADU': 'TAMIL NADU',
    'UTTARANCHAL': 'UTTARAKHAND',
    'WESTBENGAL': 'WEST BENGAL',
    'WEST  BENGAL': 'WEST BENGAL',
    'WEST BANGAL': 'WEST BENGAL',
    'WEST BENGLI': 'WEST BENGAL',
    '100000': 'UNKNOWN', # Junk value
    'BALANAGAR': 'TELANGANA', # District mapped as state erronously? Keep or map to likely state if known. Balanagar is in Telangana.
    'DARBHANGA': 'BIHAR', # District mapped as state
    'JAIPUR': 'RAJASTHAN', # District mapped as state
    'MADANAPALLE': 'ANDHRA PRADESH',
    'NAGPUR': 'MAHARASHTRA',
    'PUTTENAHALLI': 'KARNATAKA',
    'RAJA ANNAMALAI PURAM': 'TAMIL NADU',
}

def load_and_normalize(file_path, name):
    print(f"\n--- Processing {name} dataset ---")
    df = pd.read_csv(file_path)
    
    # 1. Date Normalization
    # Assuming DD-MM-YYYY format based on earlier samples (e.g., 02-03-2025)
    df['date'] = pd.to_datetime(df['date'], dayfirst=True, errors='coerce')
    
    # 2. String Normalization (State, District)
    for col in ['state', 'district']:
        if col in df.columns:
            # Uppercase and strip first
            df[col] = df[col].astype(str).str.strip().str.upper()
    
    # 3. Apply State Mapping
    if 'state' in df.columns:
        df['state'] = df['state'].replace(STATE_MAPPING)
            
    # 4. Pincode Normalization
    if 'pincode' in df.columns:
        # Convert to string, remove decimals if read as float, strip spaces
        df['pincode'] = df['pincode'].astype(str).str.replace(r'\.0$', '', regex=True).str.strip()
        
    return df

def validate_data(df, name):
    print(f"\n--- Validation for {name} ---")
    print(f"Total Rows: {len(df)}")
    print(f"Unique States: {df['state'].nunique()}")
    print(f"Unique Districts: {df['district'].nunique()}")
    print(f"Date Range: {df['date'].min()} to {df['date'].max()}")
    
    # Count unique (date, pincode) pairs
    # Note: Using state/district/pincode/date combo for uniqueness check might be safer
    # but strictly requested is (date, pincode)
    date_pin_pairs = df.groupby(['date', 'pincode']).size().reset_index().rename(columns={0:'count'})
    print(f"Unique (Date, Pincode) pairs: {len(date_pin_pairs)}")
    if len(date_pin_pairs) < len(df):
        print(f"Note: There are {len(df) - len(date_pin_pairs)} duplicate (date, pincode) entries. This implies multiple entries potentially split by district or just duplicates.")

def main():
    dfs = {}
    
    # --- Step 1 & 2: Load, Normalize, Validate ---
    for name, filename in FILES.items():
        path = os.path.join(DATA_DIR, filename)
        if not os.path.exists(path):
            print(f"Error: File not found {path}")
            return
            
        df = load_and_normalize(path, name)
        validate_data(df, name)
        dfs[name] = df

    # --- Step 3: Progressive Outer Join ---
    print("\n--- Merging Datasets ---")
    
    # 1. Merge only on natural keys (exclude derived headers like year/month)
    merge_keys = ['date', 'state', 'district', 'pincode']
    
    # Validation: Check uniqueness of keys in source data
    for name, df in dfs.items():
        unique_keys = len(df[merge_keys].drop_duplicates())
        total_rows = len(df)
        print(f"[{name}] Total Rows: {total_rows} | Unique Keys: {unique_keys}")
        if unique_keys < total_rows:
            print(f"[{name}] WARNING: Found {total_rows - unique_keys} duplicate key combinations. Aggregating prior to join...")
            # Aggregate numeric columns by keys to ensure 1:1 join
            numeric_cols = [c for c in df.columns if c not in merge_keys]
            dfs[name] = df.groupby(merge_keys)[numeric_cols].sum().reset_index()

    print("Merging Enrollment and Demographic...")
    merged_1 = pd.merge(
        dfs['enrollment'], 
        dfs['demographic'], 
        on=merge_keys, 
        how='outer',
        suffixes=('_enr', '_demo')
    )
    
    print("Merging result with Biometric...")
    final_df = pd.merge(
        merged_1, 
        dfs['biometric'], 
        on=merge_keys, 
        how='outer',
        suffixes=('', '_bio')
    )
    
    # Validation: Check post-merge row explosion
    unique_final_keys = len(final_df[merge_keys].drop_duplicates())
    total_final_rows = len(final_df)
    print(f"\n[Final Match] Total Rows: {total_final_rows} | Unique Keys: {unique_final_keys}")
    
    if total_final_rows > unique_final_keys:
        print("WARNING: Row explosion detected. Performing final aggregation.")
        # Identify all potential numeric columns dynamically
        numeric_cols = [c for c in final_df.columns if c not in merge_keys]
        final_df = final_df.groupby(merge_keys)[numeric_cols].sum().reset_index()

    # --- Step 3b: Post-Merge Derivations ---
    print("\n--- Deriving Date Components ---")
    final_df['year'] = final_df['date'].dt.year
    final_df['month'] = final_df['date'].dt.month

    # --- Step 3c: Integrity Checks ---
    print("\n--- Checking for Null Keys ---")
    null_counts = final_df[merge_keys].isnull().sum()
    if null_counts.any():
        print("WARNING: Nulls found in key columns:")
        print(null_counts[null_counts > 0])
        # Depending on strictness, we might drop these or keep them. 
        # For now, we report. 
    else:
        print("Integrity Pass: No nulls in key columns (date/state/district/pincode).")

    # --- Step 4: Missing Value Logic ---
    print("\n--- Handling Missing Values ---")
    
    # Identify numeric columns (columns starting with age, demo, bio)
    # Be precise to not fill metadata key columns if they somehow became NaN (unlikely with merge keys)
    
    # Enrollment cols
    enr_cols = [c for c in dfs['enrollment'].columns if c not in merge_keys]
    
    # Demo cols
    demo_cols = [c for c in dfs['demographic'].columns if c not in merge_keys]
    
    # Bio cols
    bio_cols = [c for c in dfs['biometric'].columns if c not in merge_keys]
    
    numeric_cols = enr_cols + demo_cols + bio_cols
    
    # Fill NaNs with 0 for these columns
    for col in numeric_cols:
        if col in final_df.columns:
            final_df[col] = final_df[col].fillna(0)
            
    # --- Step 5: Feature Engineering ---
    print("\n--- Creating National Activity Features ---")
    
    # Helper to sum specific sets of columns based on prefixes/lists
    # Ensure we are using the column names present in final_df
    
    # total_enrolments
    # Enrollment file has: age_0_5, age_5_17, age_18_greater
    final_df['total_enrolments'] = final_df[enr_cols].sum(axis=1)
    
    # total_demo_updates
    # Demo file has: demo_age_5_17, demo_age_17_
    final_df['total_demo_updates'] = final_df[demo_cols].sum(axis=1)
    
    # total_bio_updates
    # Bio file has: bio_age_5_17, bio_age_17_
    final_df['total_bio_updates'] = final_df[bio_cols].sum(axis=1)
    
    # total_aadhaar_activity
    final_df['total_aadhaar_activity'] = (
        final_df['total_enrolments'] + 
        final_df['total_demo_updates'] + 
        final_df['total_bio_updates']
    )

    # --- Step 6: Administrative & Governance Features ---
    print("\n--- Creating Governance Features ---")
    
    # 1. State Canonicalization (Handling Admin Reorg)
    # Map fragmented UTs to single modern entity
    union_territory_map = {
        'DADRA AND NAGAR HAVELI': 'DADRA AND NAGAR HAVELI AND DAMAN AND DIU',
        'DAMAN AND DIU': 'DADRA AND NAGAR HAVELI AND DAMAN AND DIU',
        'THE DADRA AND NAGAR HAVELI AND DAMAN AND DIU': 'DADRA AND NAGAR HAVELI AND DAMAN AND DIU'
    }
    # Apply mapping, default to existing state name if not in map
    final_df['state_canonical'] = final_df['state'].replace(union_territory_map)
    
    # 2. Validity Flagging (Data Quality)
    # Flag known junk/unknown states
    final_df['is_valid_state'] = final_df['state'] != 'UNKNOWN'
    
    # Reporting
    print(f"Canonical States Created: {final_df['state_canonical'].nunique()}")
    print(f"Invalid State Rows Flagged: {(~final_df['is_valid_state']).sum()}")

    # --- Step 5b: Negative Value Integrity Check ---
    print("\n--- Checking for Negative Values ---")
    numeric_features = numeric_cols + ['total_enrolments', 'total_demo_updates', 'total_bio_updates', 'total_aadhaar_activity']
    negative_mask = (final_df[numeric_features] < 0).any(axis=1)
    if negative_mask.any():
        print(f"WARNING: Found {negative_mask.sum()} rows with negative values!")
    else:
        print("Integrity Pass: No negative values in numeric columns.")

    print("\n--- Final Dataset Params ---")
    print(f"Total Rows: {len(final_df)}")
    print(f"Columns: {list(final_df.columns)}")
    print(f"Date Range: {final_df['date'].min()} to {final_df['date'].max()}")
    
    # Save
    print(f"\nSaving to {OUTPUT_FILE}...")
    final_df.to_csv(OUTPUT_FILE, index=False)
    print("Done.")

if __name__ == "__main__":
    main()
