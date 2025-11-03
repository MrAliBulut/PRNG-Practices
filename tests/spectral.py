# PRNG-Tests/tests/spectral.py

import numpy as np
from scipy.special import erfc

def spectral_test(bit_sequence, alpha):
    """
    NIST SP 800-22, Bölüm 2.6: Discrete Fourier Transform (Spectral) Test.
    Dizideki periyodik kalıpları (tekrarları) arar.
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi.
    
    Returns:
        tuple: (p_value, passed)
    """
    
    n = len(bit_sequence)
    
    # Adım 1: Diziyi (0, 1) formatından (-1, +1) formatına dönüştür
    x_i = np.where(bit_sequence == 0, -1, 1)
    
    # Adım 2: Ayrık Fourier Dönüşümünü (DFT) uygula
    # NumPy'ın Hızlı Fourier Dönüşümü (FFT) kütüphanesini kullanıyoruz
    S = np.fft.fft(x_i)
    
    # Adım 3: Spektrumun 'Modulus' (genlik/magnitude) değerlerini al
    # Sadece spektrumun ilk yarısına (n/2) bakmamız yeterli
    # S[0] (DC bileşeni) atlanır.
    M = np.abs(S[1 : n//2 + 1])
    
    # Adım 4: Teorik %95 eşik değerini (T) hesapla
    # T = sqrt( log(1/0.05) * n )
    T = np.sqrt(np.log(1 / 0.05) * n)
    
    # Adım 5: Gözlemlenen 'N_1' (eşiği aşan tepe sayısı) değerini say
    N_1 = np.sum(M < T)
    
    # Adım 6: Beklenen 'N_0' (eşiği aşması beklenen tepe sayısı)
    # n/2 tepenin %95'inin eşiğin altında olması beklenir.
    N_0 = 0.95 * (n / 2)
    
    # Adım 7: Test istatistiğini (d) hesapla
    # d = (N_1 - N_0) / sqrt( n * 0.95 * 0.05 / 4 )
    d = (N_1 - N_0) / np.sqrt(n * 0.95 * 0.05 / 2) # Formüldeki '4' '2' olmalı (n/2)
    
    # Adım 8: P-değerini hesapla
    p_value = erfc(np.abs(d) / np.sqrt(2))
    
    # Adım 9: Karar ver
    passed = (p_value >= alpha)
    
    return (p_value, passed)