
import pandas as pd
import os

DATA_DIR = 'Data/final'
FILES = ['final_enrollment.csv', 'final_demographic.csv', 'final_biometric.csv']

def analyze_file(filename):
    path = os.path.join(DATA_DIR, filename)
    print(f"\n{'='*40}")
    print(f"ANALYZING: {filename}")
    print(f"{'='*40}")
    
    df = pd.read_csv(path)
    
    # 1. Total Rows
    total_rows = len(df)
    
    # 2. Total Duplicates based on composite key (Date, State, District, Pincode)
    # Note: We need to normalize strings first to be fair, similar to the main script logic
    # otherwise 'UP' and 'up' are not seen as duplicates here but would be in the pipeline
    keys = ['date', 'state', 'district', 'pincode']
    
    # Simple normalization for accurate dup check
    if 'state' in df.columns:
        df['state'] = df['state'].astype(str).str.strip().str.upper()
    if 'district' in df.columns:
        df['district'] = df['district'].astype(str).str.strip().str.upper()
    if 'pincode' in df.columns:
        df['pincode'] = df['pincode'].astype(str).str.replace(r'\.0$', '', regex=True).str.strip()
        
    duplicates = df.duplicated(subset=keys).sum()
    
    # 3. Unique States
    unique_states = sorted(df['state'].unique().tolist())
    num_unique_states = len(unique_states)
    
    print(f"Total Rows:        {total_rows:,}")
    print(f"Total Duplicates:  {duplicates:,} (based on date, state, district, pincode)")
    print(f"Unique States:     {num_unique_states}")
    print("-" * 20)
    print("State Names:")
    for state in unique_states:
        print(f"  - {state}")

def main():
    for f in FILES:
        if os.path.exists(os.path.join(DATA_DIR, f)):
            analyze_file(f)
        else:
            print(f"File not found: {f}")

if __name__ == "__main__":
    main()
