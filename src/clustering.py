import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt

class CrimeClustering:
    def __init__(self, data):
        self.data = data
        self.scaler = StandardScaler()
        
    def perform_clustering(self):
        print("🎯 Performing clustering analysis...")
        
        # Prepare features
        features = self.data[['Latitude', 'Longitude', 'Hour', 'SeverityScore']].copy()
        features_scaled = self.scaler.fit_transform(features)
        
        # K-means clustering
        kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(features_scaled)
        
        self.data['Cluster'] = cluster_labels
        print("✅ Clustering complete!")
        
        return cluster_labels, kmeans
    
    def create_cluster_visualization(self):
        print("📊 Creating cluster visualization...")
        
        plt.figure(figsize=(12, 8))
        
        # Geographic clusters
        plt.subplot(1, 2, 1)
        scatter = plt.scatter(self.data['Longitude'], self.data['Latitude'], 
                            c=self.data['Cluster'], cmap='viridis', alpha=0.6, s=10)
        plt.colorbar(scatter, label='Cluster ID')
        plt.title('Geographic Crime Clusters')
        plt.xlabel('Longitude')
        plt.ylabel('Latitude')
        
        # Cluster sizes
        plt.subplot(1, 2, 2)
        cluster_sizes = self.data['Cluster'].value_counts().sort_index()
        plt.bar(cluster_sizes.index, cluster_sizes.values, color='lightblue')
        plt.title('Cluster Sizes')
        plt.xlabel('Cluster ID')
        plt.ylabel('Number of Crimes')
        
        plt.tight_layout()
        plt.savefig('clustering_results.png', dpi=150, bbox_inches='tight')
        plt.show()
        
        print("✅ Cluster visualization saved!")
        
        # Print cluster insights
        print("\n📈 CLUSTER INSIGHTS:")
        for cluster_id in sorted(self.data['Cluster'].unique()):
            cluster_data = self.data[self.data['Cluster'] == cluster_id]
            print(f"Cluster {cluster_id}: {len(cluster_data):,} crimes")
            print(f"  Most common: {cluster_data['Primary Type'].mode().values[0]}")
            print(f"  Avg severity: {cluster_data['SeverityScore'].mean():.2f}")
            print(f"  Avg hour: {cluster_data['Hour'].mean():.1f}\n")

if __name__ == "__main__":
    from data_loader import CrimeDataLoader
    from data_cleaner import CrimeDataCleaner
    
    loader = CrimeDataLoader()
    data = loader.load_data()
    
    cleaner = CrimeDataCleaner(data)
    cleaned_data = cleaner.clean_data()
    
    cluster_analysis = CrimeClustering(cleaned_data)
    labels, model = cluster_analysis.perform_clustering()
    cluster_analysis.create_cluster_visualization()