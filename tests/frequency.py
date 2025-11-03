# PRNG-Tests/tests/test_frequency.py

import numpy as np
from scipy.special import erfc # Tamamlayıcı Hata Fonksiyonu (erfc) için

def frequency_test(bit_sequence, alpha):
    """
    NIST SP 800-22, Bölüm 2.1: Frequency (Monobit) Testi.
    Dizideki 0 ve 1'lerin toplam sayısının dengesini kontrol eder.
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi (örn: 0.01).
    
    Returns:
        tuple: (p_value, passed)
               p_value (float): Hesaplanan olasılık değeri
               passed (bool): Testin geçip geçmediği (True/False)
    """
    
    n = len(bit_sequence) # Toplam bit sayısı (örn: 1.000.000)
    
    # Adım 1: Bit dizisini (0, 1) formatından (-1, +1) formatına dönüştür.
    # NumPy'ın 'where' fonksiyonu bu işlemi 1 milyon bit için bir
    # döngüden kat kat daha hızlı (vektörel) yapar.
    # 0 gördüğün yere -1, 1 gördüğün yere +1 koy.
    x_i = np.where(bit_sequence == 0, -1, 1)
    
    # Adım 2: Toplamı (S_n) hesapla.
    # Eğer 0 ve 1'ler dengeliyse bu toplam 0'a yakın olmalıdır.
    S_n = np.sum(x_i)
    
    # Adım 3: Test İstatistiğini (S_obs) hesapla.
    # S_obs = |S_n| / sqrt(n)
    S_obs = np.abs(S_n) / np.sqrt(n)
    
    # Adım 4: P-değerini (p_value) hesapla.
    # p_value = erfc( S_obs / sqrt(2) )
    p_value = erfc(S_obs / np.sqrt(2))
    
    # Adım 5: Karar ver.
    # p_value, alpha'dan büyük veya eşitse test BAŞARILI (True)
    passed = (p_value >= alpha)
    
    # 'run_tests.py' bu iki değeri (tuple olarak) bekliyor
    return (p_value, passed)