import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import os

# Set page config
st.set_page_config(
    page_title="Urban Safety Intelligence Platform",
    page_icon="🚨",
    layout="wide"
)

class CrimeDataGenerator:
    """Self-contained data generator for the app"""
    def __init__(self):
        self.data = None
    
    def generate_sample_data(self, num_records=10000):
        st.info("📊 Generating sample crime data...")
        
        np.random.seed(42)
        
        crime_types = ['THEFT', 'BATTERY', 'CRIMINAL DAMAGE', 'ASSAULT', 
                      'NARCOTICS', 'BURGLARY', 'MOTOR VEHICLE THEFT', 'ROBBERY']
        crime_weights = [0.25, 0.20, 0.15, 0.12, 0.10, 0.08, 0.06, 0.04]
        
        # Generate dates
        start_date = datetime(2023, 1, 1)
        dates = []
        for i in range(num_records):
            random_days = np.random.randint(0, 365)
            random_hours = np.random.randint(0, 24)
            random_date = start_date + timedelta(days=random_days, hours=random_hours)
            dates.append(random_date)
        
        data = {
            'ID': range(1, num_records + 1),
            'Case Number': [f'C{i:08d}' for i in range(1, num_records + 1)],
            'Date': dates,
            'Primary Type': np.random.choice(crime_types, num_records, p=crime_weights),
            'Location Description': np.random.choice([
                'STREET', 'RESIDENCE', 'APARTMENT', 'SIDEWALK', 'PARKING LOT',
                'SCHOOL', 'RESTAURANT', 'BAR', 'HOTEL'
            ], num_records),
            'Arrest': np.random.choice([True, False], num_records, p=[0.3, 0.7]),
            'Domestic': np.random.choice([True, False], num_records, p=[0.2, 0.8]),
            'District': np.random.randint(1, 12, num_records),
            'Latitude': np.random.uniform(41.7, 42.0, num_records),
            'Longitude': np.random.uniform(-87.9, -87.6, num_records)
        }
        
        self.data = pd.DataFrame(data)
        self.data['Date'] = pd.to_datetime(self.data['Date'])
        
        # Add temporal features
        self.data['Hour'] = self.data['Date'].dt.hour
        self.data['DayOfWeek'] = self.data['Date'].dt.dayofweek
        self.data['Month'] = self.data['Date'].dt.month
        self.data['IsWeekend'] = (self.data['DayOfWeek'] >= 5).astype(int)
        
        # Time categories
        self.data['TimeOfDay'] = pd.cut(self.data['Hour'], 
                                      bins=[0, 6, 12, 18, 24],
                                      labels=['Night', 'Morning', 'Afternoon', 'Evening'])
        
        # Severity scores
        severity_map = {
            'ROBBERY': 8, 'ASSAULT': 7, 'BATTERY': 6, 'BURGLARY': 5,
            'THEFT': 4, 'CRIMINAL DAMAGE': 3, 'NARCOTICS': 2, 'MOTOR VEHICLE THEFT': 5
        }
        self.data['SeverityScore'] = self.data['Primary Type'].map(severity_map).fillna(3)
        
        st.success(f"✅ Generated {len(self.data):,} crime records")
        return self.data

class CrimeAnalyzer:
    """Self-contained analyzer for the app"""
    def __init__(self, data):
        self.data = data
        self.results = {}
    
    def analyze(self):
        # Crime type distribution
        self.results['crime_types'] = self.data['Primary Type'].value_counts()
        
        # Temporal patterns
        self.results['hourly'] = self.data.groupby('Hour').size()
        self.results['daily'] = self.data.groupby('DayOfWeek').size()
        self.results['monthly'] = self.data.groupby('Month').size()
        
        # Arrest rates
        self.results['arrest_rates'] = self.data.groupby('Primary Type')['Arrest'].mean()
        
        return self.results

class CrimeClustering:
    """Self-contained clustering for the app"""
    def __init__(self, data):
        self.data = data
        self.scaler = StandardScaler()
    
    def perform_clustering(self, n_clusters=5):
        # Prepare features
        features = self.data[['Latitude', 'Longitude', 'Hour', 'SeverityScore']].copy()
        features_scaled = self.scaler.fit_transform(features)
        
        # K-means clustering
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(features_scaled)
        
        self.data['Cluster'] = cluster_labels
        return cluster_labels, kmeans

def main():
    st.title("🚨 Urban Safety Intelligence Platform")
    st.markdown("### Making Cities Safer Through Data-Driven Decisions")
    
    # Initialize session state
    if 'data' not in st.session_state:
        st.session_state.data = None
    if 'analyzer' not in st.session_state:
        st.session_state.analyzer = None
    if 'clustering' not in st.session_state:
        st.session_state.clustering = None
    
    # Sidebar
    st.sidebar.title("Navigation")
    app_sections = [
        "📊 Dashboard Overview",
        "📍 Crime Hotspots", 
        "🕐 Temporal Analysis",
        "🎯 ML Clustering"
    ]
    selected_section = st.sidebar.selectbox("Go to", app_sections)
    
    # Data generation
    if st.session_state.data is None:
        st.sidebar.info("Generate data first to start analysis")
        if st.sidebar.button("🎲 Generate Sample Data"):
            with st.spinner('Generating crime data...'):
                generator = CrimeDataGenerator()
                st.session_state.data = generator.generate_sample_data(5000)
                st.session_state.analyzer = CrimeAnalyzer(st.session_state.data)
                st.session_state.analyzer.analyze()
                st.rerun()
    
    # Show sections only if data exists
    if st.session_state.data is not None:
        if selected_section == "📊 Dashboard Overview":
            show_dashboard()
        elif selected_section == "📍 Crime Hotspots":
            show_hotspots()
        elif selected_section == "🕐 Temporal Analysis":
            show_temporal_analysis()
        elif selected_section == "🎯 ML Clustering":
            show_clustering()
    else:
        st.info("👆 Click 'Generate Sample Data' in the sidebar to get started!")

def show_dashboard():
    st.header("📊 Crime Analytics Dashboard")
    
    data = st.session_state.data
    analyzer = st.session_state.analyzer
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Crimes", f"{len(data):,}")
    with col2:
        unique_crimes = data['Primary Type'].nunique()
        st.metric("Crime Types", unique_crimes)
    with col3:
        arrest_rate = data['Arrest'].mean() * 100
        st.metric("Arrest Rate", f"{arrest_rate:.1f}%")
    with col4:
        domestic_rate = data['Domestic'].mean() * 100
        st.metric("Domestic Incidents", f"{domestic_rate:.1f}%")
    
    # Quick insights
    st.subheader("🚨 Quick Insights")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Top 5 Crime Types:**")
        top_crimes = data['Primary Type'].value_counts().head()
        for crime, count in top_crimes.items():
            st.write(f"- {crime}: {count:,} incidents")
            
    with col2:
        st.write("**Time Patterns:**")
        peak_hour = data['Hour'].mode().values[0]
        peak_day = data['DayOfWeek'].mode().values[0]
        day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        st.write(f"- Peak Hour: {peak_hour}:00")
        st.write(f"- Peak Day: {day_names[peak_day]}")
    
    # Data preview
    st.subheader("📋 Crime Data Preview")
    st.dataframe(data.head(10))

def show_hotspots():
    st.header("📍 Crime Hotspot Analysis")
    
    data = st.session_state.data
    
    st.subheader("🗺️ Crime Distribution Map")
    
    # Create scatter plot
    fig, ax = plt.subplots(figsize=(12, 8))
    scatter = ax.scatter(data['Longitude'], data['Latitude'],
                       c=data['SeverityScore'], alpha=0.6, cmap='Reds', s=20)
    plt.colorbar(scatter, ax=ax, label='Severity Score')
    ax.set_title('Crime Locations by Severity')
    ax.set_xlabel('Longitude')
    ax.set_ylabel('Latitude')
    ax.grid(True, alpha=0.3)
    st.pyplot(fig)
    
    # Hotspot statistics
    st.subheader("🔍 Hotspot Statistics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Crimes by District:**")
        district_counts = data['District'].value_counts().head(10)
        fig, ax = plt.subplots(figsize=(10, 6))
        district_counts.plot(kind='bar', ax=ax, color='coral')
        ax.set_title('Crimes by Police District')
        ax.set_xlabel('District')
        ax.set_ylabel('Number of Crimes')
        plt.xticks(rotation=45)
        st.pyplot(fig)
        
    with col2:
        st.write("**Crime Locations:**")
        location_counts = data['Location Description'].value_counts().head(8)
        fig, ax = plt.subplots(figsize=(10, 6))
        location_counts.plot(kind='pie', ax=ax, autopct='%1.1f%%')
        ax.set_title('Crimes by Location Type')
        st.pyplot(fig)

def show_temporal_analysis():
    st.header("🕐 Temporal Crime Patterns")
    
    data = st.session_state.data
    analyzer = st.session_state.analyzer
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Crimes by Hour of Day")
        hourly_counts = data['Hour'].value_counts().sort_index()
        fig, ax = plt.subplots(figsize=(10, 6))
        hourly_counts.plot(kind='line', ax=ax, color='blue', marker='o', linewidth=2)
        ax.set_title('Crime Frequency by Hour')
        ax.set_xlabel('Hour of Day')
        ax.set_ylabel('Number of Crimes')
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)
        
    with col2:
        st.subheader("📅 Crimes by Day of Week")
        daily_counts = data['DayOfWeek'].value_counts().sort_index()
        fig, ax = plt.subplots(figsize=(10, 6))
        daily_counts.plot(kind='bar', ax=ax, color='green', alpha=0.7)
        ax.set_title('Crime Frequency by Day of Week')
        ax.set_xlabel('Day of Week (0=Monday)')
        ax.set_ylabel('Number of Crimes')
        st.pyplot(fig)
    
    # Time-of-day analysis
    st.subheader("🌙 Crime Distribution by Time of Day")
    time_of_day_counts = data['TimeOfDay'].value_counts()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Crimes by Time Category:**")
        for time_cat, count in time_of_day_counts.items():
            percentage = (count / len(data)) * 100
            st.write(f"- {time_cat}: {count:,} crimes ({percentage:.1f}%)")
            
    with col2:
        fig, ax = plt.subplots(figsize=(8, 6))
        time_of_day_counts.plot(kind='bar', ax=ax, color=['darkblue', 'lightblue', 'orange', 'red'])
        ax.set_title('Crimes by Time of Day')
        ax.set_xlabel('Time Category')
        ax.set_ylabel('Number of Crimes')
        plt.xticks(rotation=45)
        st.pyplot(fig)

def show_clustering():
    st.header("🎯 Machine Learning Clustering")
    
    data = st.session_state.data
    
    st.info("""
    🔍 **What is Clustering?**
    Clustering groups similar crimes together based on location, time, and severity. 
    This helps identify patterns that aren't visible to the naked eye!
    """)
    
    n_clusters = st.slider("Number of Clusters", min_value=2, max_value=8, value=5)
    
    if st.button("Run Clustering Analysis"):
        with st.spinner('Running clustering analysis...'):
            clustering = CrimeClustering(data)
            labels, model = clustering.perform_clustering(n_clusters=n_clusters)
            
            st.success("Clustering completed!")
            
            # Show cluster visualization
            st.subheader("📍 Geographic Crime Clusters")
            
            fig, ax = plt.subplots(figsize=(12, 8))
            scatter = ax.scatter(data['Longitude'], data['Latitude'],
                               c=data['Cluster'], cmap='viridis', alpha=0.6, s=20)
            plt.colorbar(scatter, ax=ax, label='Cluster ID')
            ax.set_title('Geographic Crime Clusters')
            ax.set_xlabel('Longitude')
            ax.set_ylabel('Latitude')
            ax.grid(True, alpha=0.3)
            st.pyplot(fig)
            
            # Cluster statistics
            st.subheader("📊 Cluster Analysis")
            
            cluster_summary = data.groupby('Cluster').agg({
                'Primary Type': lambda x: x.mode()[0],
                'SeverityScore': 'mean',
                'Hour': 'mean',
                'Latitude': 'mean',
                'Longitude': 'mean'
            }).round(2)
            
            cluster_summary.columns = ['Most Common Crime', 'Avg Severity', 'Avg Hour', 'Avg Lat', 'Avg Lon']
            st.dataframe(cluster_summary)
            
            st.write("**🚨 Key Findings:**")
            largest_cluster = data['Cluster'].value_counts().index[0]
            highest_severity = cluster_summary['Avg Severity'].idxmax()
            
            st.write(f"- Largest cluster: **Cluster {largest_cluster}**")
            st.write(f"- Highest severity: **Cluster {highest_severity}**")
            st.write(f"- Total clusters created: **{n_clusters}**")

if __name__ == "__main__":
    main()