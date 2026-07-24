# Aadhaar Lifecycle Intelligence
**A transaction-level analysis of how Aadhaar activity shifted from enrolment to identity maintenance across India in 2025.**

## Problem Statement
India's Aadhaar operations are no longer only about onboarding new residents. This project identifies where enrolment, demographic updates, and biometric updates are driving demand so operations can be planned by geography and lifecycle stage.

## Data Source & Scale
- **Source:** [NEEDS INPUT: original UIDAI/API/source URL is not documented in the repo]
- **Raw records:** **4,938,837** rows across enrolment, demographic update, and biometric update extracts
- **Merged analysis base:** **2,308,243** unique date-state-district-pincode rows after key-level aggregation
- **Time period:** **March 1, 2025 to December 31, 2025**; no August records appear in the processed monthly output
- **Geography:** **36 valid canonical states/UTs**, **1,001 districts**, and **19,814 pincodes**

## Methodology
- Merged 12 raw CSV extracts into three final transaction-type datasets.
- Standardized dates, state names, district names, and pincodes.
- Aggregated duplicate records on `date`, `state`, `district`, and `pincode`.
- Joined enrolment, demographic, and biometric activity into one national activity base.
- Built monthly trend, state lifecycle, and district stress features.
- Created visual outputs for national trends, state typology, district stress, and decision support.

## Key Findings
- **Biometric updates led the system with 56.04% of all activity**, versus **39.60% demographic updates** and **4.37% enrolments** across valid records.
- **April 2025 was the biometric peak at 82.98% of monthly activity**, followed by **81.83% in May** and **80.60% in June**.
- **Uttar Pradesh generated the highest activity volume with 19.14M transactions**, ahead of **Maharashtra at 14.65M** and **Bihar at 10.32M**.
- **30 of 36 states/UTs were biometric-intensive**, while **5 were demographic-update dominant** and **1 was enrolment-dominant**.
- **West Bengal was the clearest demographic-update outlier**, with **57.18%** of activity from demographic updates and only **37.28%** from biometric updates.
- **The top 6 district stress hotspots were all in Maharashtra**: Pune, Thane, Nashik, Solapur, Ahmadnagar, and Nanded.

## Dashboard
🔗 Live Dashboard: [link] **[TO BE ADDED]**

The dashboard will show national activity mix, state lifecycle profiles, and district-level operational stress hotspots. **[TO BE ADDED]**

## Tech Stack
Python, pandas, NumPy, Matplotlib, Seaborn, CSV, Markdown.

## How to Run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pandas numpy matplotlib seaborn

python Extras_to_learn_scripting/merge.py
# Update absolute paths in Data/process_aadhaar_data.py and Data/analyze_aadhaar_trends.py to repo-relative paths before rerunning:
python Data/process_aadhaar_data.py
python Data/analyze_aadhaar_trends.py
python Data/generate_visuals.py
```

