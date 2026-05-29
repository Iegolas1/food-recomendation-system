"""
MODULE: Boolean Logic
════════════════════════════════════════════════════════════════════════════════

Implementasi Aljabar Boolean untuk sistem rekomendasi tempat makan.

FORMULA UTAMA:
    F(B, J, R) = B ∧ (J ∨ R)
    
    B = 1 jika budget sesuai (harga ≤ budget user)
    J = 1 jika jarak dekat (jarak ≤ jarak_max user)
    R = 1 jika rating bagus (rating ≥ min_rating user)

INTERPRETASI:
    • Budget adalah SYARAT MUTLAK (harus B = 1)
    • Jarak dan Rating bersifat FLEKSIBEL (cukup salah satu saja = 1)
    • Jika B = 0, hasil otomatis 0 (Tidak Direkomendasikan)
    • Jika B = 1 dan (J = 1 atau R = 1), hasil 1 (Direkomendasikan)

KATEGORI REKOMENDASI:
    • Sangat Direkomendasikan: B=1, J=1, R=1
    • Direkomendasikan: B=1, (J=1 atau R=1)
    • Tidak Direkomendasikan: B=0 atau (B=1, J=0, R=0)

════════════════════════════════════════════════════════════════════════════════
"""

import pandas as pd


def evaluate_boolean(B: int, J: int, R: int) -> int:
    """
    Evaluasi fungsi Boolean F(B,J,R) = B ∧ (J ∨ R)
    
    Parameters:
    -----------
    B : int
        Budget sesuai (1 = ya, 0 = tidak)
    J : int
        Jarak dekat (1 = ya, 0 = tidak)
    R : int
        Rating bagus (1 = ya, 0 = tidak)
    
    Returns:
    --------
    int
        1 jika direkomendasikan, 0 jika tidak
    """
    return int(B and (J or R))


def categorize_recommendation(B: int, J: int, R: int) -> str:
    """
    Kategorisasi rekomendasi ke dalam tiga level berdasarkan Boolean logic.
    
    Parameters:
    -----------
    B, J, R : int
        Nilai Boolean input
    
    Returns:
    --------
    str
        Kategori rekomendasi:
        - "Sangat Direkomendasikan" jika B=1, J=1, R=1
        - "Direkomendasikan" jika B=1 dan (J=1 atau R=1)
        - "Tidak Direkomendasikan" untuk selainnya
    """
    if B == 0:
        return "Tidak Direkomendasikan"
    elif J == 1 and R == 1:
        return "Sangat Direkomendasikan"
    elif J == 1 or R == 1:
        return "Direkomendasikan"
    else:
        return "Tidak Direkomendasikan"


def generate_truth_table() -> pd.DataFrame:
    """
    Generate tabel kebenaran lengkap untuk F(B,J,R) = B ∧ (J ∨ R)
    
    Menghasilkan semua 8 kombinasi (2³) dari input B, J, R.
    
    Returns:
    --------
    pd.DataFrame
        Tabel dengan kolom:
        - B, J, R (input)
        - J ∨ R (intermediate result)
        - F = B ∧ (J ∨ R) (final result)
        - Kategori (descriptive)
    """
    rows = []
    
    for B in [0, 1]:
        for J in [0, 1]:
            for R in [0, 1]:
                J_or_R = int(J or R)
                F = evaluate_boolean(B, J, R)
                kategori = categorize_recommendation(B, J, R)
                
                rows.append({
                    "B": B,
                    "J": J,
                    "R": R,
                    "J ∨ R": J_or_R,
                    "F": F,
                    "Kategori": kategori
                })
    
    return pd.DataFrame(rows)


def explain_decision(B: int, J: int, R: int) -> str:
    """
    Menjelaskan keputusan rekomendasi secara naratif.
    
    Parameters:
    -----------
    B, J, R : int
        Nilai Boolean input
    
    Returns:
    --------
    str
        Penjelasan detail alasan keputusan
    """
    b_text = "✓ Sesuai" if B else "✗ Tidak Sesuai"
    j_text = "✓ Dekat" if J else "✗ Jauh"
    r_text = "✓ Bagus" if R else "✗ Rendah"
    
    kategori = categorize_recommendation(B, J, R)
    
    explanation = f"""
Budget:     {b_text}
Jarak:      {j_text}
Rating:     {r_text}

Analisis:
"""
    
    if B == 0:
        explanation += "❌ Budget tidak sesuai → TIDAK DIREKOMENDASIKAN (syarat mutlak)"
    elif J == 1 and R == 1:
        explanation += "✅ Budget sesuai, jarak dekat DAN rating bagus → SANGAT DIREKOMENDASIKAN"
    elif J == 1:
        explanation += "✅ Budget sesuai, jarak dekat (rating fleksibel) → DIREKOMENDASIKAN"
    elif R == 1:
        explanation += "✅ Budget sesuai, rating bagus (jarak fleksibel) → DIREKOMENDASIKAN"
    else:
        explanation += "❌ Budget sesuai tapi jarak jauh DAN rating rendah → TIDAK DIREKOMENDASIKAN"
    
    return explanation


if __name__ == "__main__":
    # Test
    print("=" * 60)
    print("TABEL KEBENARAN: F(B,J,R) = B ∧ (J ∨ R)")
    print("=" * 60)
    print(generate_truth_table().to_string(index=False))
    
    print("\n" + "=" * 60)
    print("CONTOH PENJELASAN")
    print("=" * 60)
    print(explain_decision(1, 1, 0))
