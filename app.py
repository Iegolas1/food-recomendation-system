import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Import modules
sys.path.insert(0, str(Path(__file__).parent))
from modules.boolean_logic import (
    evaluate_boolean,
    categorize_recommendation,
    generate_truth_table,
    explain_decision
)
from modules.set_operation import filter_by_sets
from modules.spl_solver import SPLSolver, get_default_weights, get_spl_info
from modules.matrix_process import (
    build_matrix,
    normalize_matrix,
    calculate_scores,
    rank_results
)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="Sistem Rekomendasi Makanan v3.0 🍽️",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ═══════════════════════════════════════════════════════════════════════════════
# DATA LOADING
# ═══════════════════════════════════════════════════════════════════════════════

@st.cache_data
def load_data():
    """Load dataset makanan"""
    if Path("data/makanan.csv").exists():
        return pd.read_csv("data/makanan.csv")
    else:
        return pd.read_csv("makanan.csv")


def init_session_state():
    """Initialize session state"""
    if "data" not in st.session_state:
        st.session_state.data = load_data()


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN APPLICATION
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    init_session_state()
    
    # Main tabs
    tab1, tab2, tab3 = st.tabs(["🎯 Rekomendasi", "📈 Ranking", "📚 Pembelajaran"])
    
    # ─── TAB 1: REKOMENDASI ───
    with tab1:
        st.title("🍽️ Sistem Rekomendasi Makanan")
        st.markdown("""
        **Tahap 1: Filtering** menggunakan Teori Himpunan  
        **Tahap 2: Klasifikasi** menggunakan Aljabar Boolean  
        **Tahap 3: Ranking** menggunakan SPL & Matriks
        """)
        
        # Sidebar configuration
        with st.sidebar:
            st.header("⚙️ Kriteria Pencarian")
            
            df = st.session_state.data
            
            budget = st.slider(
                "💰 Budget Maksimal (Rp)",
                min_value=int(df["harga"].min()),
                max_value=int(df["harga"].max()),
                value=int(df["harga"].median()),
                step=5000
            )
            
            jarak = st.slider(
                "📍 Jarak Maksimal (meter)",
                min_value=int(df["jarak"].min()),
                max_value=int(df["jarak"].max()),
                value=int(df["jarak"].median()),
                step=50
            )
            
            min_rating = st.slider(
                "⭐ Rating Minimal",
                min_value=df["rating"].min(),
                max_value=df["rating"].max(),
                value=4.0,
                step=0.1
            )
        
        # TAHAP 1: FILTERING
        df = st.session_state.data.copy()
        df_filtered, set_info = filter_by_sets(df, budget, jarak, min_rating)
        
        # TAHAP 2: KLASIFIKASI BOOLEAN
        df_filtered["B"] = (df_filtered["harga"] <= budget).astype(int)
        df_filtered["J"] = (df_filtered["jarak"] <= jarak).astype(int)
        df_filtered["R"] = (df_filtered["rating"] >= min_rating).astype(int)
        df_filtered["F"] = df_filtered.apply(
            lambda row: evaluate_boolean(row["B"], row["J"], row["R"]),
            axis=1
        )
        df_filtered["kategori"] = df_filtered.apply(
            lambda row: categorize_recommendation(row["B"], row["J"], row["R"]),
            axis=1
        )
        
        # TAHAP 3: RANKING (SPL + Matrix)
        M, cols = build_matrix(df_filtered)
        M_norm = normalize_matrix(M)
        weights = get_default_weights()
        scores = calculate_scores(M_norm, weights)
        df_ranked = rank_results(df_filtered, scores)
        
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        total = len(df_ranked)
        sangat = len(df_ranked[df_ranked["kategori"] == "Sangat Direkomendasikan"])
        rekomen = len(df_ranked[df_ranked["kategori"] == "Direkomendasikan"])
        tidak = len(df_ranked[df_ranked["kategori"] == "Tidak Direkomendasikan"])
        
        with col1:
            st.metric("📊 Total Data", total)
        with col2:
            st.metric("⭐⭐⭐ Sangat Rekomen", sangat)
        with col3:
            st.metric("⭐⭐ Rekomen", rekomen)
        with col4:
            st.metric("❌ Tidak Rekomen", tidak)
        
        # Show formula
        st.markdown("---")
        st.subheader("📋 Formula yang Digunakan")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            **Aljabar Boolean (Kategori)**
            ```
            F(B,J,R) = B ∧ (J ∨ R)
            ```
            Menentukan kategori rekomendasi
            """)
        
        with col2:
            st.markdown("""
            **Teori Himpunan (Filtering)**
            ```
            A ∩ (B ∪ C)
            ```
            Filter kandidat yang sesuai kriteria
            """)
        
        # Show results
        st.markdown("---")
        st.subheader("📊 Hasil Lengkap")
        
        display_cols = ["nama", "kategori", "harga", "jarak", "rating", "skor_ranking", "rank_dalam_kategori"]
        
        st.dataframe(
            df_ranked[display_cols],
            use_container_width=True,
            hide_index=True
        )
        
        # Show explanation
        st.markdown("---")
        st.subheader("📖 Penjelasan Boolean")
        
        if st.checkbox("Tunjukkan simulator Boolean"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                B_sim = st.radio("B (Budget)", [0, 1], format_func=lambda x: "Sesuai ✓" if x else "Tidak ✗", key="B_sim")
            
            with col2:
                J_sim = st.radio("J (Jarak)", [0, 1], format_func=lambda x: "Dekat ✓" if x else "Jauh ✗", key="J_sim")
            
            with col3:
                R_sim = st.radio("R (Rating)", [0, 1], format_func=lambda x: "Bagus ✓" if x else "Rendah ✗", key="R_sim")
            
            st.markdown("---")
            result = evaluate_boolean(B_sim, J_sim, R_sim)
            kategori_result = categorize_recommendation(B_sim, J_sim, R_sim)
            
            if result == 1:
                if kategori_result == "Sangat Direkomendasikan":
                    st.success(f"### ⭐⭐⭐ {kategori_result}")
                else:
                    st.info(f"### ⭐⭐ {kategori_result}")
            else:
                st.error(f"### ❌ {kategori_result}")
            
            st.write(explain_decision(B_sim, J_sim, R_sim))
    
    # ─── TAB 2: RANKING ───
    with tab2:
        st.title("📈 Sistem Ranking dengan SPL & Matriks")
        st.markdown("""
        Setelah makanan diklasifikasi dengan Boolean, 
        hasil dirankking menggunakan SPL untuk menentukan bobot 
        dan Matriks untuk menghitung skor.
        """)
        
        # Show SPL info
        st.subheader("⚖️ SPL untuk Menentukan Bobot")
        
        spl_solver = SPLSolver(option="option1")
        st.write(spl_solver.get_equation_representation())
        
        st.info("""
        **Catatan Penting:**
        - Bobot ditentukan oleh SPL, BUKAN dari slider user
        - Budget selalu memiliki bobot terbesar (0.50 = 50%)
        - Jarak dan Rating masing-masing 0.25 (25%)
        - Bobot ini TETAP dan digunakan untuk semua pengguna
        """)
        
        # Show ranking process
        st.markdown("---")
        st.subheader("📐 Proses Ranking")
        
        st.markdown("""
        **Langkah 1: Normalisasi Matriks**
        - Ubah nilai harga, jarak, rating ke skala [0, 1]
        - Budget & Jarak: diinvers (nilai kecil = skor tinggi)
        - Rating: normal (nilai besar = skor tinggi)
        
        **Langkah 2: Hitung Skor**
        ```
        skor = (0.50 × budget_norm) + (0.25 × jarak_norm) + (0.25 × rating_norm)
        ```
        
        **Langkah 3: Urutkan**
        - Per kategori (Sangat Rekomen → Rekomen → Tidak)
        - Dalam kategori: skor tertinggi ke terendah
        """)
        
        # Explain the role
        st.markdown("---")
        st.subheader("🎯 Peran SPL dalam Sistem")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            **SPL BUKAN untuk:**
            - ❌ Menentukan kategori rekomendasi
            - ❌ Keputusan apakah direkomendasikan atau tidak
            - ❌ Menerima input bobot dari user
            """)
        
        with col2:
            st.markdown("""
            **SPL HANYA untuk:**
            - ✅ Menghasilkan bobot tetap (0.50, 0.25, 0.25)
            - ✅ Ranking hasil yang sudah lolos Boolean
            - ✅ Menentukan urutan prioritas
            """)
    
    # ─── TAB 3: PEMBELAJARAN ───
    with tab3:
        st.title("📚 Pelajari Konsep Matematika")
        
        learning_tabs = st.tabs([
            "1️⃣ Logika",
            "2️⃣ Himpunan",
            "3️⃣ Boolean",
            "4️⃣ SPL",
            "5️⃣ Matriks"
        ])
        
        # Tab 1: Logika
        with learning_tabs[0]:
            st.header("🧠 Logika Matematika")
            st.markdown("""
            **Fungsi:** Dasar pengambilan keputusan
            
            - Proposisi: Pernyataan benar/salah
            - Operator: AND (∧), OR (∨), NOT (¬)
            - Aturan: Kombinasi proposisi untuk keputusan
            
            **Dalam Sistem:**
            - B (Budget), J (Jarak), R (Rating) adalah proposisi
            - Formula F(B,J,R) = B ∧ (J ∨ R) adalah kombinasi logika
            """)
        
        # Tab 2: Himpunan
        with learning_tabs[1]:
            st.header("🎯 Teori Himpunan")
            st.markdown("""
            **Fungsi:** Filtering/memilih kandidat
            
            - A = makanan dengan budget sesuai
            - B = makanan dengan jarak dekat
            - C = makanan dengan rating bagus
            
            **Operasi:**
            - Union (∪): B ∪ C (dekat ATAU rating bagus)
            - Intersection (∩): A ∩ (B ∪ C) (hasil filter)
            
            **Dalam Sistem:**
            - Filtering makanan sesuai kriteria user
            - Menghasilkan kandidat yang akan diklasifikasi
            """)
        
        # Tab 3: Boolean
        with learning_tabs[2]:
            st.header("⚡ Aljabar Boolean")
            st.markdown("""
            **Fungsi:** Menentukan KATEGORI rekomendasi
            
            **Formula:** F(B,J,R) = B ∧ (J ∨ R)
            
            **Kategori:**
            - Sangat Rekomen: B=1, J=1, R=1
            - Rekomen: B=1, (J=1 atau R=1)
            - Tidak Rekomen: Selainnya
            
            **Tabel Kebenaran:**
            """)
            
            truth_table = generate_truth_table()
            st.dataframe(truth_table, use_container_width=True, hide_index=True)
        
        # Tab 4: SPL
        with learning_tabs[3]:
            st.header("📐 Sistem Persamaan Linear (SPL)")
            st.markdown("""
            **Fungsi:** Menentukan BOBOT RANKING (bukan kategori!)
            
            **Sistem Persamaan:**
            ```
            (1) w₁ + w₂ + w₃ = 1      [Normalisasi]
            (2) w₁ = 2·w₂              [Budget 2x Jarak]
            (3) w₁ = 2·w₃              [Budget 2x Rating]
            ```
            
            **Solusi:**
            - w₁ (Budget) = 0.50
            - w₂ (Jarak) = 0.25
            - w₃ (Rating) = 0.25
            
            **Catatan:**
            - SPL HANYA menghasilkan bobot tetap
            - BUKAN untuk menentukan kategori
            - HANYA untuk ranking hasil yang sudah lolos Boolean
            """)
        
        # Tab 5: Matriks
        with learning_tabs[4]:
            st.header("🔢 Matriks")
            st.markdown("""
            **Fungsi:** Menghitung SKOR RANKING
            
            **Proses:**
            1. BUILD: Konversi data ke matriks numerik [harga, jarak, rating]
            2. NORMALIZE: Min-max scaling per kolom
               - Budget & Jarak: diinvers (nilai kecil = skor tinggi)
               - Rating: normal (nilai besar = skor tinggi)
            3. SCORE: Hitung skor = 0.50·budget + 0.25·jarak + 0.25·rating
            4. RANK: Urutkan dari skor tertinggi
            
            **Contoh:**
            """)
            
            example_df = pd.DataFrame({
                'Makanan': ['A', 'B', 'C'],
                'Harga': [25000, 18000, 20000],
                'Jarak': [150, 80, 100],
                'Rating': [4.8, 4.8, 4.9]
            })
            st.dataframe(example_df, use_container_width=True, hide_index=True)
        
        # Integration
        st.markdown("---")
        st.subheader("🔗 Integrasi Semua Konsep")
        
        st.markdown("""
        | Tahap | Konsep | Fungsi | Output |
        |-------|--------|--------|--------|
        | 1 | Himpunan | Filtering | Kandidat makanan |
        | 2 | Boolean | Klasifikasi | Kategori (Sangat/Rekomen/Tidak) |
        | 3 | SPL | Bobot | Bobot ranking [0.50, 0.25, 0.25] |
        | 3 | Matriks | Scoring | Skor ranking per makanan |
        | 3 | - | Ranking | Urutan hasil akhir |
        
        **Alur Lengkap:**
        1. User input kriteria (budget, jarak, rating)
        2. Himpunan filter kandidat
        3. Logika & Boolean klasifikasi kategori
        4. SPL & Matriks ranking urutan
        5. Hasil final ditampilkan terurut
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #999; font-size: 0.85rem; padding: 2rem 0;">
        <p><strong>Sistem Rekomendasi Makanan - Version 3.0</strong></p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
