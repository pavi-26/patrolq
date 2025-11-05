import pandas as pd
import numpy as np

class CrimeDataCleaner:
    def __init__(self, data):
        self.data = data
        self.cleaned_data = None
        
    def clean_data(self):
        print("🧹 Cleaning data...")
        
        df = self.data.copy()
        
        # Handle missing values
        df = df.dropna(subset=['Latitude', 'Longitude', 'Date'])
        
        # Extract temporal features
        df['Hour'] = df['Date'].dt.hour
        df['DayOfWeek'] = df['Date'].dt.dayofweek
        df['Month'] = df['Date'].dt.month
        df['Year'] = df['Date'].dt.year
        df['IsWeekend'] = (df['DayOfWeek'] >= 5).astype(int)
        
        # Time categories
        df['TimeOfDay'] = pd.cut(df['Hour'], 
                                bins=[0, 6, 12, 18, 24],
                                labels=['Night', 'Morning', 'Afternoon', 'Evening'])
        
        # Severity scores
        severity_map = {
            'ROBBERY': 8, 'ASSAULT': 7, 'BATTERY': 6, 'BURGLARY': 5,
            'THEFT': 4, 'CRIMINAL DAMAGE': 3, 'NARCOTICS': 2, 'MOTOR VEHICLE THEFT': 5
        }
        df['SeverityScore'] = df['Primary Type'].map(severity_map).fillna(3)
        
        self.cleaned_data = df
        print(f"✅ Data cleaning complete! Final shape: {df.shape}")
        return df
    
    def get_report(self):
        if self.cleaned_data is None:
            return "Run clean_data() first."
            
        report = f"""
        📊 CLEANING REPORT
        =================
        Original: {len(self.data):,} records
        Cleaned: {len(self.cleaned_data):,} records
        
        New Features:
        - Hour, DayOfWeek, Month, Year
        - IsWeekend, TimeOfDay
        - SeverityScore
        
        Ready for analysis! 🎯
        """
        return report

if __name__ == "__main__":
    from data_loader import CrimeDataLoader
    
    loader = CrimeDataLoader()
    data = loader.load_data()
    
    cleaner = CrimeDataCleaner(data)
    cleaned_data = cleaner.clean_data()
    
    print(cleaner.get_report())
    print("\nSample cleaned data:")
    print(cleaned_data[['Primary Type', 'Hour', 'TimeOfDay', 'SeverityScore']].head())