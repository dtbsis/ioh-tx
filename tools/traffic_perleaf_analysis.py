import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine

# Konfigurasi Database
DB_CONFIG = {
    "host": "36.67.62.245",
    "port": "8082",
    "database": "sisai_ioh_tx",
    "user": "postgres",
    "password": "0t7YxsUv1Vh"
}

def analyze_traffic_per_leaf():
    try:
        engine = create_engine(f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}")
        
        # 1. Ambil Data (Mapping + Load)
        print("🔄 Memproses data...")
        lsm = pd.read_sql("SELECT link_id, src_node, dst_node, util_latest_pct, capacity_latest_mbps FROM public.link_site_mapping", engine)
        load = pd.read_sql("SELECT site_id, eth_load_peak_mbps, traffic_payload_gb FROM public.eth_site_load", engine)

        # 2. Hitung Degree (Leaf Count)
        all_nodes = pd.concat([lsm['src_node'], lsm['dst_node']])
        node_counts = all_nodes.value_counts().reset_index()
        node_counts.columns = ['site_id', 'leaf_count']

        # 3. Gabungkan trafik ke masing-masing site
        site_stats = node_counts.merge(load, on='site_id', how='left')

        # 4. FEATURE ENGINEERING: Traffic per Leaf
        # Kita tambahkan 1e-5 untuk menghindari pembagian dengan nol
        site_stats['peak_per_leaf'] = site_stats['eth_load_peak_mbps'] / (site_stats['leaf_count'] + 1e-5)
        site_stats['payload_per_leaf'] = site_stats['traffic_payload_gb'] / (site_stats['leaf_count'] + 1e-5)

        # 5. Visualisasi: Mencari Outlier Hub
        plt.figure(figsize=(12, 7))
        scatter = plt.scatter(site_stats['leaf_count'], site_stats['peak_per_leaf'], 
                             c=site_stats['eth_load_peak_mbps'], cmap='YlOrRd', alpha=0.6)
        plt.colorbar(scatter, label='Total Peak Load Site (Mbps)')
        
        plt.title('Analisis Efisiensi Hub: Jumlah Cabang vs Beban per Cabang', fontsize=14)
        plt.xlabel('Jumlah Cabang (Leaf Degree)')
        plt.ylabel('Trafik per Cabang (Mbps/Leaf)')
        plt.grid(True, linestyle='--', alpha=0.7)
        
        plt.savefig('traffic_per_leaf_analysis.png', dpi=300)
        
        # 6. Identifikasi 5 Hub Paling Berisiko
        # Kriteria: Leaf banyak (>3) DAN beban per leaf tinggi
        risky_hubs = site_stats[site_stats['leaf_count'] > 3].sort_values(by='peak_per_leaf', ascending=False).head(5)
        
        print("\n" + "="*50)
        print("⚠️ TOP 5 HUB PALING KRITIS (BEBAN PER CABANG TINGGI):")
        print(risky_hubs[['site_id', 'leaf_count', 'peak_per_leaf', 'eth_load_peak_mbps']])
        print("="*50)

    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    analyze_traffic_per_leaf()