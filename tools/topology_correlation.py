import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from sqlalchemy import create_engine

# Konfigurasi Database
DB_CONFIG = {
    "host": "36.67.62.245",
    "port": "8082",
    "database": "sisai_ioh_tx",
    "user": "postgres",
    "password": "0t7YxsUv1Vh"
}

def analyze_topology():
    try:
        engine = create_engine(f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}")
        
        # 1. Ambil data mapping rute
        lsm = pd.read_sql("SELECT link_id, src_node, dst_node, util_latest_pct, capacity_latest_mbps FROM public.link_site_mapping", engine)
        
        # 2. Hitung "Degree" (Jumlah koneksi per site)
        # Ini untuk menentukan mana Hub dan mana Leaf
        all_nodes = pd.concat([lsm['src_node'], lsm['dst_node']])
        node_counts = all_nodes.value_counts().reset_index()
        node_counts.columns = ['site_id', 'leaf_count']

        # 3. Gabungkan kembali ke data link
        lsm = lsm.merge(node_counts, left_on='src_node', right_on='site_id', how='left').drop('site_id', axis=1)
        lsm.rename(columns={'leaf_count': 'src_leaf_degree'}, inplace=True)
        
        # 4. Analisis Korelasi: Apakah jumlah leaf berpengaruh ke utilitas?
        corr = lsm[['util_latest_pct', 'src_leaf_degree', 'capacity_latest_mbps']].corr()
        
        # 5. Visualisasi Insight
        plt.figure(figsize=(12, 6))
        
        # Plot: Jumlah Leaf vs Utilitas
        sns.boxplot(data=lsm, x='src_leaf_degree', y='util_latest_pct', palette='viridis')
        plt.title('Apakah Site dengan Banyak Cabang (Hub) Lebih Sering Macet?', fontsize=14)
        plt.xlabel('Jumlah Cabang/Leaf yang Terkoneksi ke Site')
        plt.ylabel('Link Utilization (%)')
        
        plt.savefig('topology_impact_analysis.png', dpi=300)
        print("✅ Analisis Topologi disimpan: topology_impact_analysis.png")
        print("\nKorelasi Struktur Jaringan:")
        print(corr['util_latest_pct'])

    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    analyze_topology()