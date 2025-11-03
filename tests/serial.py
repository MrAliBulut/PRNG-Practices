# PRNG-Tests/tests/serial.py

import numpy as np
from scipy.special import gammaincc

def _bits_to_int(bits):
    """
    Bir bit dizisini (numpy array) bir tamsayıya dönüştürür.
    """
    # Hızlı vektörel çarpım: [1, 0, 1] -> 1*4 + 0*2 + 1*1 = 5
    m = len(bits)
    powers_of_2 = 2**np.arange(m - 1, -1, -1)
    return np.dot(bits, powers_of_2)

def _psi_squared(m, n, bit_sequence):
    """
    NIST SP 800-22, Bölüm 2.11.2'deki Psi-Kare (psi^2) 
    değerini hesaplayan yardımcı fonksiyon.
    
    m-bitlik kalıpların frekansını sayar.
    """
    if m == 0:
        return 0.0
        
    k = 2**m # m-bitlik kalıp sayısı (örn: m=8 için 256)
    
    # Frekans sayacı (tüm kalıplar için)
    v_i = np.zeros(k, dtype=np.int32)
    
    # 1. Adım: Tüm n-bitlik diziyi "çakışan" (overlapping)
    # pencere ile tara ve frekansları say
    for i in range(n):
        # Diziyi dairesel (circular) olarak ele al
        # (örn: son bitler için başa dön)
        
        # Pencereyi oluştur
        window = np.zeros(m, dtype=np.int8)
        for j in range(m):
            window[j] = bit_sequence[(i + j) % n]
            
        # Pencereyi tamsayıya dönüştür ve sayacı artır
        idx = _bits_to_int(window)
        v_i[idx] += 1
        
    # 2. Adım: Psi-Kare (psi^2) istatistiğini hesapla
    # psi^2 = (2^m / n) * SUM( (v_i - n/2^m)^2 )
    
    expected_freq = n / k # n / (2**m)
    term = (v_i - expected_freq)**2
    psi_sq = (k / n) * np.sum(term)
    
    return psi_sq
    

def serial_test(bit_sequence, alpha, m=8):
    """
    NIST SP 800-22, Bölüm 2.11: Serial Test.
    m-bitlik, (m-1)-bitlik ve (m-2)-bitlik kalıpların
    frekans dağılımının tekdüzeliğini (uniformity) kontrol eder.
    
    Bu test İKİ adet p-değeri döndürür.
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi.
        m (int): Blok uzunluğu (performans için m=8 seçtik)
    
    Returns:
        list: [(p_value_1, passed_1), (p_value_2, passed_2)]
    """
    
    n = len(bit_sequence)
    
    # 1. Adım: m, m-1 ve m-2 için Psi-Kare değerlerini hesapla
    psi_sq_m   = _psi_squared(m, n, bit_sequence)
    psi_sq_m_1 = _psi_squared(m - 1, n, bit_sequence)
    psi_sq_m_2 = _psi_squared(m - 2, n, bit_sequence)
    
    # 2. Adım: İki adet Delta (del) istatistiğini hesapla
    del_psi_sq = psi_sq_m - psi_sq_m_1
    del_sq_psi_sq = psi_sq_m - 2 * psi_sq_m_1 + psi_sq_m_2
    
    # 3. Adım: İki adet p-değeri hesapla
    
    # P-değeri 1 (Delta Psi-Kare için)
    df_1 = 2**(m - 2) # Serbestlik derecesi
    p_value_1 = gammaincc(df_1, del_psi_sq / 2)
    
    # P-değeri 2 (Delta-Kare Psi-Kare için)
    df_2 = 2**(m - 3) # Serbestlik derecesi
    p_value_2 = gammaincc(df_2, del_sq_psi_sq / 2)
    
    # 4. Adım: Kararları ver
    passed_1 = (p_value_1 >= alpha)
    passed_2 = (p_value_2 >= alpha)
    
    # Test çatımız (run_tests.py) bir liste bekliyor
    return [(p_value_1, passed_1), (p_value_2, passed_2)]