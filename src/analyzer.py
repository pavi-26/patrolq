import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

class CrimeAnalyzer:
    def __init__(self, data):
        self.data = data
        self.results = {}
        
    def analyze_patterns(self):
        print("🔍 Analyzing crime patterns...")
        
        # Crime type distribution
        self.results['crime_types'] = self.data['Primary Type'].value_counts()
        
        # Temporal patterns
        self.results['hourly'] = self.data.groupby('Hour').size()
        self.results['daily'] = self.data.groupby('DayOfWeek').size()
        self.results['monthly'] = self.data.groupby('Month').size()
        
        # Arrest rates
        self.results['arrest_rates'] = self.data.groupby('Primary Type')['Arrest'].mean()
        
        print("✅ Analysis complete!")
        return self.results
    
    def create_visualizations(self):
        print("📊 Creating visualizations...")
        
        plt.figure(figsize=(15, 10))
        
        # Plot 1: Crime types
        plt.subplot(2, 2, 1)
        self.results['crime_types'].head(8).plot(kind='bar', color='red', alpha=0.7)
        plt.title('Top Crime Types')
        plt.xticks(rotation=45)
        
        # Plot 2: Hourly pattern
        plt.subplot(2, 2, 2)
        self.results['hourly'].plot(kind='line', color='blue', marker='o')
        plt.title('Crimes by Hour')
        plt.xlabel('Hour of Day')
        
        # Plot 3: Daily pattern
        plt.subplot(2, 2, 3)
        self.results['daily'].plot(kind='bar', color='green', alpha=0.7)
        plt.title('Crimes by Day of Week')
        plt.xlabel('Day (0=Monday)')
        
        # Plot 4: Arrest rates
        plt.subplot(2, 2, 4)
        self.results['arrest_rates'].sort_values(ascending=False).head(6).plot(kind='bar', color='orange')
        plt.title('Arrest Rates by Crime Type')
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        plt.savefig('crime_analysis.png', dpi=150, bbox_inches='tight')
        plt.show()
        
        print("✅ Visualizations saved as crime_analysis.png")

if __name__ == "__main__":
    from data_loader import CrimeDataLoader
    from data_cleaner import CrimeDataCleaner
    
    loader = CrimeDataLoader()
    data = loader.load_data()
    
    cleaner = CrimeDataCleaner(data)
    cleaned_data = cleaner.clean_data()
    
    analyzer = CrimeAnalyzer(cleaned_data)
    results = analyzer.analyze_patterns()
    analyzer.create_visualizations()