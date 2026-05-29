"""
MODULE: SPL Solver - REVISED
════════════════════════════════════════════════════════════════════════════════

PERAN SPL DALAM SISTEM:
- SPL TIDAK LAGI menentukan kategori rekomendasi
- SPL HANYA menentukan RANKING/URUTAN dari hasil yang sudah lolos Boolean
- Menghasilkan BOBOT TETAP untuk scoring ranking

ARSITEKTUR SISTEM:
1. Boolean → Menentukan KATEGORI (Sangat/Rekomen/Tidak)
2. SPL → Menentukan BOBOT untuk ranking
3. Matriks → Menghitung SKOR ranking

BOBOT TETAP:
Option 1 (Recommended):
  w_budget = 0.50  (Budget = syarat utama)
  w_jarak = 0.25
  w_rating = 0.25

Option 2 (Alternative):
  w_budget = 0.60  (Budget lebih penting)
  w_jarak = 0.20
  w_rating = 0.20

SPL REPRESENTATION:
  (1) w₁ + w₂ + w₃ = 1           [Normalisasi]
  (2) w₁ = 2·w₂                   [Budget = 2x Jarak]
  (3) w₁ = 2·w₃                   [Budget = 2x Rating]
  
  Solusi: w₁=0.5, w₂=0.25, w₃=0.25

════════════════════════════════════════════════════════════════════════════════
"""

import numpy as np
import pandas as pd
from typing import Dict, Tuple


class SPLSolver:
    """
    SPL Solver dengan bobot TETAP.
    
    Digunakan HANYA untuk menentukan bobot ranking.
    Bukan untuk menentukan kategori rekomendasi.
    """
    
    def __init__(self, option: str = "option1"):
        """
        Initialize SPL Solver dengan bobot tetap.
        
        Parameters:
        -----------
        option : str
            "option1": w_budget=0.50, w_jarak=0.25, w_rating=0.25
            "option2": w_budget=0.60, w_jarak=0.20, w_rating=0.20
        """
        if option == "option1":
            self.w_budget = 0.50
            self.w_jarak = 0.25
            self.w_rating = 0.25
        elif option == "option2":
            self.w_budget = 0.60
            self.w_jarak = 0.20
            self.w_rating = 0.20
        else:
            # Default ke option1
            self.w_budget = 0.50
            self.w_jarak = 0.25
            self.w_rating = 0.25
        
        # Verify normalization
        total = self.w_budget + self.w_jarak + self.w_rating
        assert abs(total - 1.0) < 1e-10, f"Bobot tidak ternormalisasi: {total}"
    
    def get_weights(self) -> np.ndarray:
        """
        Dapatkan array bobot.
        
        Returns:
        --------
        np.ndarray
            Array [w_budget, w_jarak, w_rating]
        """
        return np.array([self.w_budget, self.w_jarak, self.w_rating])
    
    def get_equation_representation(self) -> str:
        """
        Dapatkan representasi SPL dalam bentuk persamaan.
        
        Returns:
        --------
        str
            Penjelasan SPL
        """
        lines = [
            "SISTEM PERSAMAAN LINEAR (SPL)",
            "=" * 60,
            "",
            "Persamaan:",
            f"(1) w₁ + w₂ + w₃ = 1         [Normalisasi]",
            f"(2) w₁ = 2·w₂                 [Budget = 2x Jarak]",
            f"(3) w₁ = 2·w₃                 [Budget = 2x Rating]",
            "",
            "Solusi SPL:",
            f"w₁ (Budget) = {self.w_budget:.2f}  ({self.w_budget*100:.0f}%)",
            f"w₂ (Jarak)  = {self.w_jarak:.2f}  ({self.w_jarak*100:.0f}%)",
            f"w₃ (Rating) = {self.w_rating:.2f}  ({self.w_rating*100:.0f}%)",
            "",
            "Interpretasi:",
            f"- Budget mendapat bobot terbesar ({self.w_budget*100:.0f}%)",
            f"- Jarak dan Rating masing-masing ({self.w_jarak*100:.0f}%, {self.w_rating*100:.0f}%)",
            f"- Bobot ini TETAP (tidak diubah user)",
            "=" * 60,
        ]
        return "\n".join(lines)


def get_default_weights() -> np.ndarray:
    """
    Dapatkan bobot default dari SPL.
    
    Returns:
    --------
    np.ndarray
        Array [w_budget, w_jarak, w_rating] = [0.5, 0.25, 0.25]
    """
    solver = SPLSolver(option="option1")
    return solver.get_weights()


def get_spl_info() -> Dict:
    """
    Dapatkan informasi lengkap tentang SPL.
    
    Returns:
    --------
    dict
        Informasi SPL termasuk persamaan dan solusi
    """
    solver = SPLSolver(option="option1")
    weights = solver.get_weights()
    
    return {
        "w_budget": weights[0],
        "w_jarak": weights[1],
        "w_rating": weights[2],
        "total": weights.sum(),
        "equation": solver.get_equation_representation(),
        "peran": "SPL digunakan untuk menentukan BOBOT RANKING (bukan kategori rekomendasi)"
    }


if __name__ == "__main__":
    # Test
    solver = SPLSolver(option="option1")
    print(solver.get_equation_representation())
    
    print("\n\nBobot diperoleh dari SPL:")
    weights = solver.get_weights()
    print(f"w_budget = {weights[0]}")
    print(f"w_jarak = {weights[1]}")
    print(f"w_rating = {weights[2]}")
