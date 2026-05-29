"""
MODULE: Set Operation (Teori Himpunan)
════════════════════════════════════════════════════════════════════════════════

Implementasi operasi himpunan untuk filtering data makanan.

TIGA HIMPUNAN UTAMA:
    A = {makanan | harga ≤ budget}           (Budget sesuai)
    B = {makanan | jarak ≤ jarak_max}        (Jarak dekat)
    C = {makanan | rating ≥ rating_min}      (Rating bagus)

OPERASI HASIL:
    Hasil = A ∩ (B ∪ C)
    
    = makanan yang budget sesuai DAN (dekat atau rating bagus)

EQUIVALENCE DENGAN BOOLEAN:
    A ∩ (B ∪ C) ≡ B ∧ (J ∨ R)
    
    Kedua notasi ini merepresentasikan logika yang sama:
    • A = B (budget harus sesuai)
    • B ∪ C = (J ∨ R) (jarak atau rating boleh salah satu)

════════════════════════════════════════════════════════════════════════════════
"""

import pandas as pd
from typing import Dict, Set, Tuple


def filter_by_sets(df: pd.DataFrame, budget: int, jarak: int, min_rating: float) -> Tuple[pd.DataFrame, Dict]:
    """
    Filter makanan menggunakan operasi himpunan: A ∩ (B ∪ C)
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame makanan dengan kolom: harga, jarak, rating
    budget : int
        Budget maksimal (Rp)
    jarak : int
        Jarak maksimal (meter)
    min_rating : float
        Rating minimal (0-5)
    
    Returns:
    --------
    tuple
        (filtered_df, set_info)
        - filtered_df: DataFrame hasil filter
        - set_info: informasi tentang operasi himpunan
    """
    # Definisikan himpunan A (Budget wajib)
    A = set(df[df["harga"] <= budget].index)
    
    # Definisikan himpunan B (Jarak)
    B = set(df[df["jarak"] <= jarak].index)
    
    # Definisikan himpunan C (Rating)
    C = set(df[df["rating"] >= min_rating].index)
    
    # Union B ∪ C
    B_union_C = B | C
    
    # Intersection A ∩ (B ∪ C)
    result_idx = A & B_union_C
    
    # Set info untuk referensi
    set_info = {
        "A": len(A),
        "B": len(B),
        "C": len(C),
        "B_union_C": len(B_union_C),
        "result": len(result_idx)
    }
    
    # Return filtered dataframe dan info
    filtered_df = df.copy()
    filtered_df['in_result'] = filtered_df.index.isin(result_idx)
    
    return filtered_df, set_info


def get_set_membership(df: pd.DataFrame, budget: int, jarak: int, min_rating: float) -> pd.DataFrame:
    """
    Dapatkan informasi membership setiap item dalam himpunan A, B, C.
    
    Parameters:
    -----------
    df : pd.DataFrame
        Data makanan
    budget, jarak, min_rating : numeric
        Kriteria filter
    
    Returns:
    --------
    pd.DataFrame
        DataFrame dengan kolom membership (A, B, C)
    """
    df_copy = df.copy()
    
    # Membership dalam himpunan
    df_copy['dalam_A'] = df_copy["harga"] <= budget
    df_copy['dalam_B'] = df_copy["jarak"] <= jarak
    df_copy['dalam_C'] = df_copy["rating"] >= min_rating
    
    # Membership dalam operasi
    df_copy['dalam_B∪C'] = df_copy['dalam_B'] | df_copy['dalam_C']
    df_copy['dalam_A∩(B∪C)'] = df_copy['dalam_A'] & df_copy['dalam_B∪C']
    
    return df_copy


if __name__ == "__main__":
    # Test
    sample_df = pd.DataFrame({
        "nama": ["A", "B", "C", "D", "E"],
        "harga": [15000, 25000, 30000, 50000, 60000],
        "jarak": [100, 200, 300, 400, 500],
        "rating": [4.5, 4.7, 4.6, 4.3, 4.2]
    })
    
    filtered, info = filter_by_sets(sample_df, 30000, 300, 4.5)
    print("Filter Info:", info)
    print("\nFiltered Data:")
    print(filtered[['nama', 'harga', 'jarak', 'rating', 'in_result']])
