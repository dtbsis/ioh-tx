import pandas as pd
from sqlalchemy import create_engine

# Konfigurasi Database
DB_CONFIG = {
    "host": "36.67.62.245",
    "port": "8082",
    "database": "sisai_ioh_tx",
    "user": "postgres",
    "password": "0t7YxsUv1Vh"
}

def generate_priority_list():
    try:
        engine = create_engine(f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}")
        
        # 1. Ambil data gabungan
        query = """
        SELECT 
            lsm.link_id, 
            lsm.src_node, 
            lsm.dst_node, 
            lsm.capacity_latest_mbps as cap,
            lsm.throughput_latest_mbps as thp,
            lsm.util_latest_pct as util,
            load.eth_load_peak_mbps as peak
        FROM public.link_site_mapping lsm
        LEFT JOIN public.eth_site_load load ON lsm.src_node = load.site_id
        WHERE lsm.capacity_latest_mbps > 0
        """
        df = pd.read_sql(query, engine)

        # 2. Tambahkan Leaf Degree untuk konteks risiko
        all_nodes = pd.concat([df['src_node'], df['dst_node']])
        node_counts = all_nodes.value_counts().to_dict()
        df['leaf_degree'] = df['src_node'].map(node_counts)

        # 3. Simulasi Pertumbuhan Trafik 10%
        growth_factor = 1.10
        df['predicted_peak'] = df['peak'] * growth_factor
        df['predicted_util'] = (df['predicted_peak'] / df['cap']) * 100
        
        # 4. Hitung Sisa Kapasitas (Headroom)
        df['headroom_mbps'] = df['cap'] - df['peak']

        # 5. Filter Link yang akan CRITICAL (Util > 85% setelah kenaikan 10%)
        # Kita prioritaskan yang punya Leaf Degree tinggi karena dampaknya luas
        priority_list = df[df['predicted_util'] > 85].sort_values(
            by=['leaf_degree', 'predicted_util'], ascending=False
        )

        print("\n" + "="*80)
        print("🚨 DECONGESTION PRIORITY LIST (PREDICTION: +10% TRAFFIC GROWTH) 🚨")
        print("="*80)
        output_cols = ['link_id', 'leaf_degree', 'util', 'predicted_util', 'headroom_mbps']
        print(priority_list[output_cols].head(10).to_string(index=False))
        print("="*80)
        
        # Save to CSV untuk report manajemen
        priority_list.to_csv('decongestion_priority_report.csv', index=False)
        print("✅ Report lengkap disimpan: decongestion_priority_report.csv")

    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    generate_priority_list()