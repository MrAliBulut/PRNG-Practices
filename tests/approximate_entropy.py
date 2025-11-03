# PRNG-Tests/tests/approximate_entropy.py

import numpy as np
from scipy.special import gammaincc

def _bits_to_int(bits):
    """
    Bir bit dizisini (numpy array) bir tamsayıya dönüştürür.
    ('serial.py' dosyasından kopyalandı)
    """
    m = len(bits)
    powers_of_2 = 2**np.arange(m - 1, -1, -1)
    return np.dot(bits, powers_of_2)

def _phi(m, n, bit_sequence):
    """
    NIST SP 800-22, Bölüm 2.12.3'teki Phi (Φ)
    değerini hesaplayan yardımcı fonksiyon.
    
    m-bitlik kalıpların entropi katkısını hesaplar.
    """
    if m == 0:
        return 0.0
        
    k = 2**m # m-bitlik kalıp sayısı (örn: m=8 için 256)
    
    # Frekans sayacı (tüm kalıplar için)
    v_i = np.zeros(k, dtype=np.int32)
    
    # 1. Adım: Diziyi dairesel hale getir (sondan başa dön)
    # m-bitlik n adet kalıp çıkarmak için m-1 bit ekle
    aug_sequence = np.concatenate((bit_sequence, bit_sequence[:m - 1]))
    
    # 2. Adım: Frekansları say
    for i in range(n):
        window = aug_sequence[i : i + m]
        idx = _bits_to_int(window)
        v_i[idx] += 1
        
    # 3. Adım: C_i oranlarını hesapla (C_i = v_i / n)
    C_i = v_i / n
    
    # 4. Adım: Phi'yi hesapla (log(0) hatalarını önle)
    # Φ = SUM [ C_i * log(C_i) ]
    phi = np.sum(C_i[C_i > 0] * np.log(C_i[C_i > 0]))
    
    return phi

def approximate_entropy_test(bit_sequence, alpha, m=8):
    """
    NIST SP 800-22, Bölüm 2.12: Approximate Entropy Test (ApEn).
    m-bitlik ve (m+1)-bitlik kalıpların frekanslarına
    dayalı olarak "düzenliliği" (regularity) ölçer.
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi.
        m (int): Blok uzunluğu (performans için m=8 seçtik)
    
    Returns:
        tuple: (p_value, passed)
    """
    
    n = len(bit_sequence)
    
    # 1. Adım: m ve m+1 için Phi değerlerini hesapla
    phi_m = _phi(m, n, bit_sequence)
    phi_m_plus_1 = _phi(m + 1, n, bit_sequence)
    
    # 2. Adım: Chi-Square (X^2) test istatistiğini hesapla
    # X^2 = 2n * [ log(2) - (Φ(m) - Φ(m+1)) ]
    chi_squared_obs = 2 * n * (np.log(2) - (phi_m - phi_m_plus_1))
    
    # 3. Adım: P-değerini hesapla
    # Serbestlik derecesi df = 2^(m-1)
    df = 2**(m - 1)
    p_value = gammaincc(df, chi_squared_obs / 2)
    
    # 4. Adım: Karar ver
    passed = (p_value >= alpha)
    
    return (p_value, passed)