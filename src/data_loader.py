import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

class CrimeDataLoader:
    def __init__(self):
        self.data = None
        
    def generate_sample_data(self, num_records=10000):
        print("📊 Creating sample crime data...")
        
        np.random.seed(42)
        
        crime_types = ['THEFT', 'BATTERY', 'CRIMINAL DAMAGE', 'ASSAULT', 
                      'NARCOTICS', 'BURGLARY', 'MOTOR VEHICLE THEFT', 'ROBBERY']
        crime_weights = [0.25, 0.20, 0.15, 0.12, 0.10, 0.08, 0.06, 0.04]
        
        data = {
            'ID': range(1, num_records + 1),
            'Case Number': [f'C{i:08d}' for i in range(1, num_records + 1)],
            'Date': self._generate_dates(num_records),
            'Primary Type': np.random.choice(crime_types, num_records, p=crime_weights),
            'Description': ['Crime incident'] * num_records,
            'Location Description': np.random.choice([
                'STREET', 'RESIDENCE', 'APARTMENT', 'SIDEWALK', 'PARKING LOT',
                'SCHOOL', 'RESTAURANT', 'BAR', 'HOTEL'
            ], num_records),
            'Arrest': np.random.choice([True, False], num_records, p=[0.3, 0.7]),
            'Domestic': np.random.choice([True, False], num_records, p=[0.2, 0.8]),
            'District': np.random.randint(1, 12, num_records),
            'Ward': np.random.randint(1, 51, num_records),
            'Latitude': np.random.uniform(41.7, 42.0, num_records),
            'Longitude': np.random.uniform(-87.9, -87.6, num_records)
        }
        
        self.data = pd.DataFrame(data)
        print(f"✅ Created sample data with {len(self.data)} records")
        return self.data
    
    def _generate_dates(self, num_records):
        start_date = datetime(2023, 1, 1)
        dates = []
        for i in range(num_records):
            random_days = np.random.randint(0, 365)
            random_hours = np.random.randint(0, 24)
            random_date = start_date + timedelta(days=random_days, hours=random_hours)
            dates.append(random_date)
        return dates
    
    def save_data(self, filename='data/sample_crime_data.csv'):
        os.makedirs('data', exist_ok=True)
        self.data.to_csv(filename, index=False)
        print(f"💾 Data saved to {filename}")
    
    def load_data(self, filename='data/sample_crime_data.csv'):
        try:
            self.data = pd.read_csv(filename, parse_dates=['Date'])
            print(f"✅ Loaded {len(self.data)} records from {filename}")
            return self.data
        except FileNotFoundError:
            print("❌ File not found. Generating new data.")
            return self.generate_sample_data()

if __name__ == "__main__":
    loader = CrimeDataLoader()
    data = loader.generate_sample_data(5000)
    loader.save_data()
    print("Sample data:")
    print(data.head())