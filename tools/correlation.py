import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
import sys

# --- 1. KONFIGURASI DATABASE ---
DB_CONFIG = {
    "host": "36.67.62.245",
    "port": "8082",
    "database": "sisai_ioh_tx",
    "user": "postgres",
    "password": "0t7YxsUv1Vh"
}

def run_complete_analysis():
    try:
        # Koneksi menggunakan SQLAlchemy
        conn_str = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
        engine = create_engine(conn_str)

        print("📡 1. Mengambil data dari database...")
        lsm = pd.read_sql("SELECT * FROM public.link_site_mapping", engine)
        load = pd.read_sql("SELECT * FROM public.eth_site_load", engine)

        # Membersihkan nama kolom dari spasi yang tidak terlihat
        lsm.columns = lsm.columns.str.strip()
        load.columns = load.columns.str.strip()

        print(f"📊 Kolom terdeteksi di Load Table: {list(load.columns)}")

        # --- 2. DATA ENRICHMENT & FEATURE ENGINEERING ---
        print("🛠 2. Sinkronisasi Data & Filling NaNs...")
        
        # Kolom kunci dan target (disesuaikan dengan error sebelumnya)
        # Jika kolom eth_load_peak_mbps tidak ada, kita coba cari yang mirip
        target_col = 'eth_load_peak_mbps' if 'eth_load_peak_mbps' in load.columns else [c for c in load.columns if 'peak' in c.lower()][0]
        payload_col = 'traffic_payload_gb' if 'traffic_payload_gb' in load.columns else [c for c in load.columns if 'payload' in c.lower()][0]

        # Merge data Site Load ke Mapping Link (Source)
        lsm = lsm.merge(load[['site_id', target_col, payload_col]], 
                        left_on='src_node', right_on='site_id', how='left')
        lsm.rename(columns={target_col: 'src_peak_val', payload_col: 'src_payload_val'}, inplace=True)
        if 'site_id' in lsm.columns: lsm.drop(columns=['site_id'], inplace=True)

        # Merge data Site Load ke Mapping Link (Destination)
        lsm = lsm.merge(load[['site_id', target_col, payload_col]], 
                        left_on='dst_node', right_on='site_id', how='left')
        lsm.rename(columns={target_col: 'dst_peak_val', payload_col: 'dst_payload_val'}, inplace=True)
        if 'site_id' in lsm.columns: lsm.drop(columns=['site_id'], inplace=True)

        # FEATURE ENGINEERING: Membuat Parameter Agregat
        lsm['combined_site_peak'] = lsm['src_peak_val'].fillna(0) + lsm['dst_peak_val'].fillna(0)
        lsm['combined_payload'] = lsm['src_payload_val'].fillna(0) + lsm['dst_payload_val'].fillna(0)
        lsm['link_headroom'] = lsm['capacity_latest_mbps'] - lsm['throughput_latest_mbps']
        
        # Fitur Rasio (Stress Level)
        lsm['stress_level_pct'] = (lsm['combined_site_peak'] / (lsm['capacity_latest_mbps'] + 1e-5)) * 100

        # --- 3. ANALISIS KORELASI ---
        features = [
            'capacity_latest_mbps', 'throughput_latest_mbps', 'util_latest_pct',
            'combined_site_peak', 'combined_payload', 'link_headroom', 'stress_level_pct'
        ]
        
        # Menghapus baris yang masih kosong agar korelasi akurat
        df_clean = lsm[features].replace([np.inf, -np.inf], np.nan).dropna()
        corr_matrix = df_clean.corr()

        # --- 4. VISUALISASI DASHBOARD LENGKAP ---
        print("🎨 3. Membuat Dashboard Visualisasi...")
        sns.set_theme(style="whitegrid")
        fig = plt.figure(figsize=(20, 10))
        
        # Grid layout (1 Baris, 2 Kolom)
        gs = fig.add_gridspec(1, 2)

        # Plot 1: Correlation Heatmap
        ax1 = fig.add_subplot(gs[0, 0])
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        sns.heatmap(corr_matrix, mask=mask, annot=True, fmt=".2f", cmap='coolwarm', 
                    center=0, square=True, linewidths=.5, ax=ax1, annot_kws={"size": 12})
        ax1.set_title('Hubungan Antar Parameter (%)', fontsize=16, fontweight='bold', pad=20)

        # Plot 2: Regression Plot (Faktor Dominan vs Utilisasi)
        ax2 = fig.add_subplot(gs[0, 1])
        sns.regplot(data=df_clean, x='combined_site_peak', y='util_latest_pct', 
                    scatter_kws={'alpha':0.3, 'color':'teal'}, line_kws={'color':'red'}, ax=ax2)
        ax2.set_title('Beban Riil Site vs Utilisasi Link Microwave', fontsize=16, fontweight='bold', pad=20)
        ax2.set_xlabel('Total Peak Load Site (Source + Dest) [Mbps]', fontsize=12)
        ax2.set_ylabel('Link Utilization [%]', fontsize=12)

        plt.tight_layout()
        output_file = 'network_correlation_dashboard.png'
        plt.savefig(output_file, dpi=300)
        
        print(f"\n✅ ANALISIS SELESAI!")
        print(f"📁 Dashboard disimpan: {output_file}")

        # Summary Logika
        top_corr = corr_matrix['util_latest_pct'].sort_values(ascending=False)
        print("\n" + "="*45)
        print("RANKING PENGARUH TERHADAP KEMACETAN LINK:")
        for idx, val in top_corr.items():
            if idx != 'util_latest_pct':
                print(f"- {idx:20}: {val*100:6.2f}%")
        print("="*45)

    except Exception as e:
        print(f"❌ Error Detail: {e}")

if __name__ == "__main__":
    run_complete_analysis()