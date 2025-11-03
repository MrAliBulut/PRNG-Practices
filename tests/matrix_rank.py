# PRNG-Tests/tests/matrix_rank.py

import numpy as np
from scipy.special import gammaincc

def _compute_rank(matrix, M=32, Q=32):
    """
    GF(2) üzerinde (XOR kullanarak) Gauss eliminasyonu ile 
    bir binary matrisin rankını hesaplayan yardımcı fonksiyon.
    
    Args:
        matrix (numpy.ndarray): M x Q boyutunda matris
        M (int): Satır sayısı
        Q (int): Sütun sayısı
    
    Returns:
        int: Matrisin rankı
    """
    
    # Matrisin kopyası üzerinde çalışacağız
    mat = matrix.copy()
    rank = 0
    
    pivot_row = 0
    for col in range(Q):
        if pivot_row >= M:
            break
            
        # 1. Pivot Bulma
        # Bu sütunda (col), pivot_row'dan itibaren 1 olan ilk satırı bul
        i = pivot_row
        while i < M and mat[i, col] == 0:
            i += 1
            
        if i < M: # Pivot (1) bulundu
            rank += 1
            
            # 2. Pivot Satırını en üste taşı (swap)
            # Eğer i != pivot_row ise, iki satırı XOR ile swap et
            if i != pivot_row:
                mat[i] = (mat[i] ^ mat[pivot_row])
                mat[pivot_row] = (mat[i] ^ mat[pivot_row])
                mat[i] = (mat[i] ^ mat[pivot_row])
            
            # 3. Eliminasyon (Pivot altındaki tüm 1'leri 0 yap)
            # Diğer tüm satırlara (pivot_row hariç) bak
            for j in range(M):
                if j != pivot_row and mat[j, col] == 1:
                    # mat[j] = mat[j] ^ mat[pivot_row]
                    mat[j] = (mat[j] ^ mat[pivot_row])
                    
            pivot_row += 1
            
    return rank


def binary_matrix_rank_test(bit_sequence, alpha, M=32, Q=32):
    """
    NIST SP 800-22, Bölüm 2.5: Binary Matrix Rank Test.
    Diziyi M x Q matrislere böler ve bu matrislerin rank dağılımını analiz eder.
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi.
        M (int): Matris satır sayısı (genellikle 32)
        Q (int): Matris sütun sayısı (genellikle 32)
    
    Returns:
        tuple: (p_value, passed)
    """
    
    n = len(bit_sequence)
    bits_per_matrix = M * Q
    N = n // bits_per_matrix # Toplam matris sayısı
    
    # 1. Adım: Teorik olasılıkları ayarla (M=32, Q=32 için)
    #
    pi_M = 0.2888     # Tam Rank (R=32)
    pi_M_minus_1 = 0.5776 # Rank R=31
    pi_other = 0.1336 # Diğer (R <= 30)
    
    # 2. Adım: Gözlemlenen frekans sayaçlarını (F) sıfırla
    F_M = 0
    F_M_minus_1 = 0
    
    # 3. Adım: Tüm N matrisi gez
    for i in range(N):
        # Matris için bitleri al
        block = bit_sequence[i * bits_per_matrix : (i + 1) * bits_per_matrix]
        
        # 1D diziyi M x Q matrise dönüştür
        matrix = block.reshape((M, Q))
        
        # Rankı hesapla
        rank = _compute_rank(matrix, M, Q)
        
        # Sayacı artır
        if rank == M:
            F_M += 1
        elif rank == M - 1:
            F_M_minus_1 += 1
            
    # Diğerlerinin sayısı (F_other) = Toplam - F_M - F_M_minus_1
    F_other = N - F_M - F_M_minus_1
    
    # 4. Adım: Chi-Square (X^2) test istatistiğini hesapla
    # X^2 = SUM [ (Gözlemlenen - Beklenen)^2 / Beklenen ]
    
    term1 = ((F_M - N * pi_M)**2) / (N * pi_M)
    term2 = ((F_M_minus_1 - N * pi_M_minus_1)**2) / (N * pi_M_minus_1)
    term3 = ((F_other - N * pi_other)**2) / (N * pi_other)
    
    chi_squared_obs = term1 + term2 + term3
    
    # 5. Adım: P-değerini hesapla
    # Serbestlik derecesi K-1 = 3-1 = 2'dir
    # p_value = igamc( (K-1)/2, X^2 / 2 )
    p_value = gammaincc(2 / 2, chi_squared_obs / 2)
    
    # 6. Adım: Karar ver
    passed = (p_value >= alpha)
    
    return (p_value, passed)