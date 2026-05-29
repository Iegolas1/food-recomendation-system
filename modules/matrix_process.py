"""
MODULE: Matrix Processing - Untuk RANKING
════════════════════════════════════════════════════════════════════════════════

PERAN MATRIKS:
- Merepresentasikan dataset makanan dalam bentuk numerik
- Melakukan normalisasi nilai ke skala 0-1
- Menghitung skor ranking dengan bobot dari SPL

PROSES RANKING:
1. BUILD MATRIX → Konversi data ke matriks numerik
2. NORMALIZE → Min-max scaling per kolom
3. SCORE → Hitung skor = w₁·budget + w₂·jarak + w₃·rating
4. RANK → Urutkan dari skor tertinggi ke terendah

Catatan:
- Normalisasi untuk Budget & Jarak: diinvers (1 - norm)
  karena nilai KECIL lebih baik (lebih terjangkau, lebih dekat)
- Normalisasi untuk Rating: normal
  karena nilai BESAR lebih baik (rating tinggi)

════════════════════════════════════════════════════════════════════════════════
"""

import numpy as np
import pandas as pd
from typing import Tuple, List


def build_matrix(df: pd.DataFrame) -> Tuple[np.ndarray, List[str]]:
    """
    Konversi DataFrame ke matriks numerik M ∈ ℝ^(n×3)
    
    Parameters:
    -----------
    df : pd.DataFrame
        Data makanan dengan kolom: harga, jarak, rating
    
    Returns:
    --------
    tuple
        (M, cols) di mana:
        - M adalah numpy array shape (n, 3) dengan [harga, jarak, rating]
        - cols adalah list nama kolom
    """
    cols = ["harga", "jarak", "rating"]
    M = df[cols].values.astype(float)
    return M, cols


def normalize_matrix(M: np.ndarray) -> np.ndarray:
    """
    Normalisasi matriks menggunakan min-max scaling.
    
    Proses:
    1. Normalisasi per kolom ke range [0, 1]
    2. Invers kolom budget & jarak (nilai kecil = skor tinggi)
    3. Normal kolom rating (nilai besar = skor tinggi)
    
    Parameters:
    -----------
    M : np.ndarray
        Matriks data asli shape (n, 3)
        Kolom: [harga, jarak, rating]
    
    Returns:
    --------
    np.ndarray
        Matriks ternormalisasi shape (n, 3)
        Kolom: [budget_score, jarak_score, rating_score]
        Nilai: range [0, 1]
    
    Formula:
    --------
    x_norm_i = (x_i - min(x)) / (max(x) - min(x))
    
    Untuk Budget & Jarak (kolom 0, 1):
        score_final = 1 - x_norm  [diinvers]
    
    Untuk Rating (kolom 2):
        score_final = x_norm      [normal]
    """
    M_norm = np.zeros_like(M, dtype=float)
    
    # Normalisasi setiap kolom
    for j in range(M.shape[1]):
        col = M[:, j]
        min_val = col.min()
        max_val = col.max()
        
        # Handle case when all values are same
        denominator = max_val - min_val
        if denominator == 0:
            M_norm[:, j] = 0.5
        else:
            M_norm[:, j] = (col - min_val) / denominator
    
    # Invers kolom 0 (budget) dan 1 (jarak)
    # Karena nilai kecil = lebih baik
    M_norm[:, 0] = 1 - M_norm[:, 0]  # Budget
    M_norm[:, 1] = 1 - M_norm[:, 1]  # Jarak
    
    # Kolom 2 (rating) tetap normal karena nilai besar = lebih baik
    
    return M_norm


def calculate_scores(M_norm: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """
    Hitung skor ranking sebagai kombinasi linear bobot × atribut.
    
    Formula:
    --------
    score_i = w₁·budget_score_i + w₂·jarak_score_i + w₃·rating_score_i
    
    Parameters:
    -----------
    M_norm : np.ndarray
        Matriks ternormalisasi shape (n, 3)
    weights : np.ndarray
        Array bobot [w₁, w₂, w₃]
    
    Returns:
    --------
    np.ndarray
        Array skor akhir shape (n,)
        Nilai: range [0, 1]
    """
    return M_norm @ weights


def rank_results(df: pd.DataFrame, scores: np.ndarray) -> pd.DataFrame:
    """
    Lakukan ranking berdasarkan skor.
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame dengan kategori Boolean
    scores : np.ndarray
        Array skor
    
    Returns:
    --------
    pd.DataFrame
        DataFrame dengan skor dan ranking (sorted tertinggi ke terendah)
    """
    df_ranked = df.copy()
    df_ranked["skor_ranking"] = scores
    
    # Rank per kategori
    df_ranked["rank_dalam_kategori"] = 0
    
    for kategori in ["Sangat Direkomendasikan", "Direkomendasikan", "Tidak Direkomendasikan"]:
        mask = df_ranked["kategori"] == kategori
        df_ranked.loc[mask, "rank_dalam_kategori"] = \
            df_ranked.loc[mask, "skor_ranking"].rank(ascending=False, method='min').astype(int)
    
    # Sort: kategori dulu (baik ke buruk), lalu skor (tinggi ke rendah)
    kategori_order = {
        "Sangat Direkomendasikan": 0,
        "Direkomendasikan": 1,
        "Tidak Direkomendasikan": 2
    }
    df_ranked["kategori_order"] = df_ranked["kategori"].map(kategori_order)
    
    df_ranked = df_ranked.sort_values(
        by=["kategori_order", "skor_ranking"],
        ascending=[True, False]
    ).drop("kategori_order", axis=1).reset_index(drop=True)
    
    return df_ranked


def get_normalization_info(M: np.ndarray, M_norm: np.ndarray) -> str:
    """
    Dapatkan informasi tentang proses normalisasi.
    
    Parameters:
    -----------
    M : np.ndarray
        Matriks asli
    M_norm : np.ndarray
        Matriks ternormalisasi
    
    Returns:
    --------
    str
        Penjelasan proses normalisasi
    """
    lines = [
        "PROSES NORMALISASI MATRIKS",
        "=" * 60,
        "",
        "Matriks Asli (Sample 3 baris):",
        "  Harga      Jarak    Rating",
    ]
    
    for i in range(min(3, M.shape[0])):
        lines.append(f"  {M[i,0]:.0f}       {M[i,1]:.0f}       {M[i,2]:.2f}")
    
    lines.extend([
        "",
        "Matriks Ternormalisasi (Sample 3 baris):",
        "  Budget    Jarak    Rating",
    ])
    
    for i in range(min(3, M_norm.shape[0])):
        lines.append(f"  {M_norm[i,0]:.3f}     {M_norm[i,1]:.3f}    {M_norm[i,2]:.3f}")
    
    lines.extend([
        "",
        "Catatan:",
        "- Budget & Jarak: diinvers (nilai kecil = skor tinggi)",
        "- Rating: normal (nilai besar = skor tinggi)",
        "- Semua nilai dalam range [0, 1]",
        "=" * 60,
    ])
    
    return "\n".join(lines)


if __name__ == "__main__":
    # Test
    sample_df = pd.DataFrame({
        "nama": ["A", "B", "C"],
        "harga": [25000, 18000, 20000],
        "jarak": [150, 80, 100],
        "rating": [4.8, 4.8, 4.9]
    })
    
    M, cols = build_matrix(sample_df)
    print("Matriks Asli:")
    print(M)
    
    M_norm = normalize_matrix(M)
    print("\nMatriks Ternormalisasi:")
    print(M_norm)
    
    weights = np.array([0.50, 0.25, 0.25])
    scores = calculate_scores(M_norm, weights)
    print("\nSkor:")
    print(scores)
