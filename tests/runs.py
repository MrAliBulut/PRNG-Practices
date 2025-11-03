# PRNG-Tests/tests/runs.py

import numpy as np
from scipy.special import erfc

def runs_test(bit_sequence, alpha):
    """
    NIST SP 800-22, Bölüm 2.3: Runs Test.
    Dizideki 0 ve 1 bloklarının (run) toplam sayısını analiz eder.
    Çok hızlı veya çok yavaş bit değişimlerini tespit etmeyi amaçlar.
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi.
    
    Returns:
        tuple: (p_value, passed)
    """
    
    n = len(bit_sequence)
    
    # Adım 1: Ön Koşul Kontrolü (Frequency Test 2.1'den)
    # Dizideki 1'lerin oranını (pi) hesapla
    # np.sum(bit_sequence) 1'lerin sayısını verir (çünkü 0'lar toplanmaz)
    pi = np.sum(bit_sequence) / n
    
    # tau (t) = 2 / sqrt(n)
    tau = 2 / np.sqrt(n)
    
    # Eğer 1'lerin oranı 0.5'ten çok sapmışsa, test anlamsızdır.
    # Testi çalıştırma ve p_value=0 (FAIL) olarak ata.
    if np.abs(pi - 0.5) >= tau:
        p_value = 0.0
        passed = False
        return (p_value, passed)

    # Adım 2: Toplam "run" sayısını (V_n_obs) hesapla
    # Python döngüsü yerine NumPy'ın vektörel karşılaştırması
    # 1 milyon bit için binlerce kat daha hızlıdır.
    #
    # Dizi:   [0, 0, 1, 1, 1, 0, 1, 1]
    # Dizi_sol:[0, 0, 1, 1, 1, 0, 1]
    # Dizi_sağ:[0, 1, 1, 1, 0, 1, 1]
    # Farklı?: [F, T, F, F, T, T, F] -> 3 (True)
    # V_n_obs = (Farklı olanların sayısı) + 1 = 3 + 1 = 4
    # Runs: (00), (111), (0), (11) -> 4 adet run.
    V_n_obs = np.sum(bit_sequence[:-1] != bit_sequence[1:]) + 1
    
    # Adım 3: Beklenen "run" sayısını (E) hesapla
    E = 2 * n * pi * (1 - pi) + 1
    
    # Adım 4: P-değerini hesapla
    # p_value = erfc( |V_n_obs - E| / (2 * sqrt(2n) * pi * (1-pi)) )
    numerator = np.abs(V_n_obs - E)
    denominator = 2 * np.sqrt(2 * n) * pi * (1 - pi)
    
    p_value = erfc(numerator / denominator)
    
    # Adım 5: Karar ver
    passed = (p_value >= alpha)
    
    return (p_value, passed)