
import os
import glob

def merge_csv_files(folder_name, output_filename):
    # Construct the path to the folder
    folder_path = os.path.join(os.getcwd(), 'Data', folder_name)
    
    # Find all CSV files in the folder
    all_files = glob.glob(os.path.join(folder_path, "*.csv"))
    all_files.sort() # Ensure deterministic order
    
    if not all_files:
        print(f"No CSV files found in {folder_name}")
        return

    output_path = os.path.join(os.getcwd(), 'Data', output_filename)
    print(f"Merging {len(all_files)} files from {folder_name} into {output_path}...")

    with open(output_path, 'w', encoding='utf-8') as outfile:
        # Process the first file (keep header)
        with open(all_files[0], 'r', encoding='utf-8') as infile:
            outfile.write(infile.read())
        
        # Process the rest of the files (skip header)
        for filename in all_files[1:]:
            with open(filename, 'r', encoding='utf-8') as infile:
                # specific to these files, assuming 1 line header
                header = infile.readline()
                outfile.write(infile.read())
    
    print(f"Finished creating {output_filename}")

def main():
    datasets = {
        'biometric': 'final_biometric.csv',
        'demographic': 'final_demographic.csv',
        'enrollment': 'final_enrollment.csv'
    }

    for folder, output_name in datasets.items():
        merge_csv_files(folder, output_name)

if __name__ == "__main__":
    main()
