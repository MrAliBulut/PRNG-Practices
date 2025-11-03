# PRNG-Tests/tests/overlapping_template.py

import numpy as np
from scipy.special import gammaincc

def overlapping_template_test(bit_sequence, alpha):
    """
    NIST SP 800-22, Bölüm 2.8: Overlapping Template Matching Test.
    Belirli bir m-bitlik '1' şablonunun (template) çakışan 
    örneklerini sayar ve dağılımını analiz eder.
    
    Not: uyarınca m=9 şablonu (111111111),
    N=106 ve M=9434 blok parametrelerini kullanıyoruz.
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi.
    
    Returns:
        tuple: (p_value, passed)
    """
    
    n = len(bit_sequence)
    
    # --- Test Parametreleri (Örnek 2.8.3'e göre) ---
    m = 9 # Şablon uzunluğu (B = 111111111)
    template = np.ones(m) # [1, 1, 1, 1, 1, 1, 1, 1, 1]
    
    N = 106    # Blok sayısı
    M = 9434   # Her bloğun uzunluğu
    K = 6      # Kategori sayısı (0, 1, 2, 3, 4, 5+)
    
    # Kategori sınırları
    categories = [0, 1, 2, 3, 4, 5]
    
    # m=9 ve M=9434 için teorik beklenen frekanslar (pi_i)
    #
    pi_i = [0.143783, 0.139067, 0.137319, 0.129347, 0.113371, 0.337113]
    # --- End Parametreler ---

    # Gözlemlenen frekanslar için sayaçları (v_i) sıfırla
    v_i = np.zeros(K) # K=6 olduğu için [0, 0, 0, 0, 0, 0]
    
    # 1. Adım: Tüm N=106 bloğu gez
    for i in range(N):
        block = bit_sequence[i * M : (i + 1) * M]
        
        # 2. Adım: Blok içinde şablonu "çakışan" şekilde say
        # (Kayan pencere)
        count = 0
        for j in range(M - m + 1):
            window = block[j : j + m]
            if np.array_equal(window, template):
                count += 1
                
        # 3. Adım: Hangi kategoriye girdiğini bul ve sayacı artır
        if count <= categories[0]:
            v_i[0] += 1
        elif count >= categories[K - 1]: # 5+
            v_i[K - 1] += 1
        else:
            # Aradaki kategorileri bul (1, 2, 3, 4)
            for j in range(1, K - 1): # 1'den 4'e
                if count == categories[j]:
                    v_i[j] += 1
                    break
                    
    # 4. Adım: Chi-Square (X^2) test istatistiğini hesapla
    # X^2 = SUM [ (v_i - N * pi_i)^2 / (N * pi_i) ]
    chi_squared_obs = 0.0
    for i in range(K):
        expected_freq = N * pi_i[i]
        chi_squared_obs += ((v_i[i] - expected_freq)**2) / expected_freq
        
    # 5. Adım: P-değerini hesapla
    # Serbestlik derecesi K-1 = 6-1 = 5
    # p_value = igamc( (K-1)/2, X^2 / 2 )
    p_value = gammaincc((K - 1) / 2, chi_squared_obs / 2)
    
    # 6. Adım: Karar ver
    passed = (p_value >= alpha)
    
    return (p_value, passed)