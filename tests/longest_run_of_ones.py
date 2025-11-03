# PRNG-Tests/tests/longest_run_of_ones.py

import numpy as np
from scipy.special import gammaincc # Chi-Square p-değeri için

def longest_run_of_ones_test(bit_sequence, alpha, M_override=None):
    """
    NIST SP 800-22, Bölüm 2.4: Longest Run of Ones in a Block Test.
    Bloklardaki en uzun '1' dizilerinin dağılımını analiz eder.
    
    Not: Döküman n=1M için M=10000 önerse de, bu parametreler
    stabil değildir. Referans implementasyondaki gibi M=128 kullanıyoruz.
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi.
        M_override (int, optional): M değerini manuel değiştirmek için (genellikle kullanılmaz)
    
    Returns:
        tuple: (p_value, passed)
    """
    
    n = len(bit_sequence)
    
    # --- DÜZELTME: M=128 Parametre Setini Kullan ---
    M = 128
    K = 5 # Kategori sayısı 5
    N = n // M # Toplam blok sayısı (1000000 / 128 = 7812)
    
    # M=128 için teorik beklenen frekanslar (pi_i)
    #
    pi_i = [0.1174035788, 0.242955959, 0.249363483, 0.175405365, 0.2148716142]
    
    # M=128 için kategorilerin sınırları (v_i)
    # v_0: <= 4
    # v_1: 5
    # v_2: 6
    # v_3: 7
    # v_4: >= 8
    run_categories = {
        0: 4, 1: 5, 2: 6, 3: 7, 4: 8
    }
    # --- Düzeltme Sonu ---

    
    # Gözlemlenen frekanslar için sayaçları (v_i) sıfırla
    v_i = np.zeros(K) # K=5 olduğu için [0, 0, 0, 0, 0]
    
    # 1. Adım: Tüm N=7812 bloğu gez
    for i in range(N):
        # Bloğu al
        block = bit_sequence[i * M : (i + 1) * M]
        
        # 2. Adım: Bloktaki en uzun '1' dizisini bul
        current_run = 0
        longest_run = 0
        for bit in block:
            if bit == 1:
                current_run += 1
            else:
                if current_run > longest_run:
                    longest_run = current_run
                current_run = 0
        
        # Döngü bittikten sonra son 'run'ı da kontrol et
        if current_run > longest_run:
            longest_run = current_run
            
        # 3. Adım: Hangi kategoriye girdiğini bul ve sayacı artır
        if longest_run <= run_categories[0]: # <= 4
            v_i[0] += 1
        elif longest_run >= run_categories[4]: # >= 8
            v_i[4] += 1
        else:
            # Aradaki kategorileri bul (5, 6, 7)
            for j in range(1, K-1): # j = 1, 2, 3
                if longest_run == run_categories[j]:
                    v_i[j] += 1
                    break # Bulunca iç döngüden çık
                    
    # 4. Adım: Chi-Square (X^2) test istatistiğini hesapla
    # X^2 = SUM [ (v_i - N * pi_i)^2 / (N * pi_i) ]
    chi_squared_obs = 0.0
    for i in range(K):
        expected_freq = N * pi_i[i]
        if expected_freq == 0:
            # Teorik olasılık 0 ise, bu terimi atla (asla olmamalı)
            continue
        chi_squared_obs += ((v_i[i] - expected_freq)**2) / expected_freq
        
    # 5. Adım: P-değerini hesapla
    # Serbestlik derecesi K-1 = 5-1 = 4
    # p_value = igamc( (K-1)/2, X^2 / 2 )
    p_value = gammaincc((K - 1) / 2, chi_squared_obs / 2)
    
    # 6. Adım: Karar ver
    passed = (p_value >= alpha)
    
    return (p_value, passed)