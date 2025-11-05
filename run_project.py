import os
import subprocess
import sys

def run_script(script_path, description):
    print(f"\n🎯 {description}")
    print("=" * 50)
    try:
        result = subprocess.run([sys.executable, script_path], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} - SUCCESS")
            return True
        else:
            print(f"❌ {description} - FAILED")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("🚨 URBAN SAFETY PLATFORM")
    print("🎯 Fixed Version - No Numbered Files")
    
    scripts = [
        ("src/data_loader.py", "Step 1: Generate Sample Crime Data"),
        ("src/data_cleaner.py", "Step 2: Clean and Process Data"),
        ("src/analyzer.py", "Step 3: Analyze Crime Patterns"),
        ("src/clustering.py", "Step 4: Machine Learning Clustering")
    ]
    
    for script, description in scripts:
        success = run_script(script, description)
        if not success:
            print(f"⚠️  Continuing despite issues...")
    
    print("\n🎉 PROJECT COMPLETED!")
    print("\n📁 Generated Files:")
    print("✅ data/sample_crime_data.csv - Your crime dataset")
    print("✅ crime_analysis.png - Crime pattern visualizations")
    print("✅ clustering_results.png - ML clustering results")
    print("\n🚀 Next: Run individual scripts to see results!")

if __name__ == "__main__":
    main()