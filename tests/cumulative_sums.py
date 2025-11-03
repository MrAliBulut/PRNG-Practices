# PRNG-Tests/tests/cumulative_sums.py

import numpy as np
from scipy.stats import norm # Normal dağılımın CDF'i (Phi) için

def _calculate_p_value(z, n):
    """
    NIST SP 800-22, Bölüm 2.13.4'teki p-değeri formülünü
    uygulayan yardımcı fonksiyon.
    
    Args:
        z (float): Kümülatif toplamdaki maksimum mutlak sapma
        n (int): Dizinin uzunluğu
    
    Returns:
        float: p-değeri
    """
    
    # 1. Adım: Ana toplama terimi (Formülün sağ tarafı)
    sum_term_1 = 0.0
    start_k = int(np.floor((-n / z + 1) / 4))
    end_k = int(np.floor((n / z - 1) / 4))
    
    for k in range(start_k, end_k + 1):
        # Phi( (4k+1)z / sqrt(n) ) - Phi( (4k-1)z / sqrt(n) )
        term_a = norm.cdf(((4 * k + 1) * z) / np.sqrt(n))
        term_b = norm.cdf(((4 * k - 1) * z) / np.sqrt(n))
        sum_term_1 += term_a - term_b

    # 2. Adım: İkinci toplama terimi (Formülün sol tarafı)
    sum_term_2 = 0.0
    start_k = int(np.floor((-n / z - 3) / 4))
    end_k = int(np.floor((n / z - 1) / 4))
    
    for k in range(start_k, end_k + 1):
        # Phi( (4k+3)z / sqrt(n) ) - Phi( (4k+1)z / sqrt(n) )
        term_a = norm.cdf(((4 * k + 3) * z) / np.sqrt(n))
        term_b = norm.cdf(((4 * k + 1) * z) / np.sqrt(n))
        sum_term_2 += term_a - term_b
        
    # p_value = 1 - (sum_term_1 - sum_term_2)
    p_value = 1.0 - (sum_term_1 - sum_term_2)
    
    return p_value


def cumulative_sums_test(bit_sequence, alpha):
    """
    NIST SP 800-22, Bölüm 2.13: Cumulative Sums (Cusum) Test.
    Diziyi (-1, +1) dizisine çevirir ve bir "rastgele yürüyüş"
    simülasyonu yapar. Yürüyüşün 0'dan maksimum sapmasını (z) ölçer.
    
    Bu test İKİ adet p-değeri döndürür (Forward ve Backward).
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi.
    
    Returns:
        list: [(p_value_fwd, passed_fwd), (p_value_bwd, passed_bwd)]
    """
    
    n = len(bit_sequence)
    
    # 1. Adım: (0, 1) dizisini (-1, +1) dizisine dönüştür
    x_i = np.where(bit_sequence == 0, -1, 1)
    
    # --- Test 1: Forward (mode=0) ---
    
    # 2. Adım: Kümülatif toplamı hesapla (S_i)
    # S[0] = x_i[0]
    # S[1] = x_i[0] + x_i[1]
    # S[n-1] = x_i[0] + ... + x_i[n-1]
    S = np.cumsum(x_i)
    
    # 3. Adım: Maksimum mutlak sapmayı (z) bul
    # NumPy, |S_i|'nin maksimumunu bulmadan önce
    # S = [0] + S listesi (0'dan sapma) yapar.
    S_with_zero = np.concatenate(([0], S))
    z_forward = np.max(np.abs(S_with_zero))
    
    # 4. Adım: p-değerini hesapla
    p_value_fwd = _calculate_p_value(z_forward, n)
    passed_fwd = (p_value_fwd >= alpha)
    
    
    # --- Test 2: Backward (mode=1) ---
    
    # 2. Adım (Ters): Diziyi tersten al (np.flip) ve kümülatif toplamı hesapla
    S_rev = np.cumsum(np.flip(x_i))
    
    # 3. Adım (Ters): Maksimum mutlak sapmayı (z) bul
    S_rev_with_zero = np.concatenate(([0], S_rev))
    z_backward = np.max(np.abs(S_rev_with_zero))
    
    # 4. Adım (Ters): p-değerini hesapla
    p_value_bwd = _calculate_p_value(z_backward, n)
    passed_bwd = (p_value_bwd >= alpha)
    
    # Test çatımız (run_tests.py) bir liste bekliyor
    return [(p_value_fwd, passed_fwd), (p_value_bwd, passed_bwd)]