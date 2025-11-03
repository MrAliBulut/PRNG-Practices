# PRNG-Tests/tests/non_overlapping_template.py

import numpy as np
from scipy.special import gammaincc

def non_overlapping_template_test(bit_sequence, alpha):
    """
    NIST SP 800-22, Bölüm 2.7: Non-overlapping Template Matching Test.
    Belirli bir 'B' şablonunun (template) çakışmayacak şekilde
    dizide kaç kez göründüğünü sayar.
    
    Not: Bu test aslında 148 farklı şablon için çalıştırılır.
    Biz,'deki örnek olan
    m=9 ve B=000000001 şablonunu temsilci olarak kullanıyoruz.
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi.
    
    Returns:
        tuple: (p_value, passed)
    """
    
    n = len(bit_sequence)
    
    # --- Test Parametreleri (Örnek 2.7.5'e göre) ---
    m = 9 # Şablon uzunluğu
    
    # B = 000000001 şablonu
    template = np.array([0, 0, 0, 0, 0, 0, 0, 0, 1])
    
    N = 8 # Dökümanın önerdiği blok sayısı
    M = n // N # Her bloğun uzunluğu (1.000.000 / 8 = 125.000)
    # --- End Parametreler ---

    # 1. Adım: Teorik ortalama (mu) ve varyansı (sigma_squared) hesapla
    #
    mu = (M - m + 1) / (2**m)
    sigma_squared = M * ((1 / (2**m)) - ((2 * m - 1) / (2**(2 * m))))
    
    # 2. Adım: N=8 blok için W_j (gözlemlenen sayımlar) dizisini hazırla
    W_j = np.zeros(N)
    
    # 3. Adım: Her bir bloğu (N=8) gez
    for i in range(N):
        block = bit_sequence[i * M : (i + 1) * M]
        
        # 4. Adım: Blok içinde şablonu "çakışmayacak" şekilde say
        idx = 0
        while idx < (M - m + 1):
            window = block[idx : idx + m]
            
            # Şablon bulundu mu?
            if np.array_equal(window, template):
                W_j[i] += 1     # Sayacı artır
                idx += m        # Çakışmama kuralı: Şablonun bittiği yerden devam et
            else:
                idx += 1        # Şablon bulunmadı: 1 bit kaydır
                
    # 5. Adım: Chi-Square (X^2) test istatistiğini hesapla
    # X^2 = SUM [ (W_j[i] - mu)^2 / sigma_squared ]
    chi_squared_obs = np.sum(((W_j - mu)**2) / sigma_squared)
    
    # 6. Adım: P-değerini hesapla
    # Serbestlik derecesi N = 8'dir.
    # p_value = igamc(N/2, X^2 / 2)
    p_value = gammaincc(N / 2, chi_squared_obs / 2)
    
    # 7. Adım: Karar ver
    passed = (p_value >= alpha)
    
    return (p_value, passed)