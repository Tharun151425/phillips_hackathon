"""
Convert README files to CSV format
Each row contains one README file's content
"""
import csv
from pathlib import Path

# Input folder and output file
READMES_FOLDER = Path("readmes")
OUTPUT_CSV = "readmes_dataset.csv"

def main():
    # Get all markdown files
    readme_files = sorted(READMES_FOLDER.glob("readme_*.md"))
    
    if not readme_files:
        print("❌ No README files found in readmes folder!")
        return
    
    print(f"📁 Found {len(readme_files)} README files")
    
    # Create CSV
    with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        
        # Write header
        writer.writerow(['filename', 'content'])
        
        # Write each README
        for readme_file in readme_files:
            print(f"Processing: {readme_file.name}")
            
            # Read content
            content = readme_file.read_text(encoding='utf-8', errors='ignore')
            
            # Write row
            writer.writerow([readme_file.name, content])
    
    print(f"\n✅ Success! Created {OUTPUT_CSV}")
    print(f"📊 Total rows: {len(readme_files)}")

if __name__ == "__main__":
    main()
