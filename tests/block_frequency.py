# PRNG-Tests/tests/block_frequency.py

import numpy as np
from scipy.special import gammaincc # Incomplete Gamma Fonksiyonu (Chi-Square p-değeri için)

def block_frequency_test(bit_sequence, alpha, M=10000):
    """
    NIST SP 800-22, Bölüm 2.2: Frequency Test within a Block.
    Diziyi M-bitlik bloklara böler ve her bloktaki 1'lerin oranının
    0.5'e yakın olup olmadığını Chi-Square testi ile kontrol eder.
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi.
        M (int): Her bir bloğun bit uzunluğu.
    
    Returns:
        tuple: (p_value, passed)
    """
    
    n = len(bit_sequence) # Toplam bit sayısı (1.000.000)
    N = n // M            # Toplam blok sayısı (1.000.000 / 10000 = 100)
    
    # Diziyi N x M'lik bir matrise dönüştür (fazlalığı at)
    # Sadece N*M'lik kısmı alıyoruz
    sequence_trimmed = bit_sequence[:N * M]
    blocks = sequence_trimmed.reshape((N, M))
    
    # 2. Adım: Her bir bloktaki 1'lerin oranını (pi_i) hesapla
    # np.sum(axis=1), her satırın (bloğun) toplamını (1'lerin sayısını) verir
    sum_of_ones_per_block = np.sum(blocks, axis=1)
    
    # pi_i = (bloktaki 1'ler) / M
    pi_i = sum_of_ones_per_block / M
    
    # 3. Adım: Chi-Square (X^2) test istatistiğini hesapla
    # X^2 = 4 * M * SUM( (pi_i - 0.5)^2 )
    chi_squared_obs = 4 * M * np.sum((pi_i - 0.5)**2)
    
    # 4. Adım: P-değerini hesapla
    # p_value = igamc(N/2, X^2 / 2)
    # gammaincc, scipy'deki igamc fonksiyonudur.
    p_value = gammaincc(N / 2, chi_squared_obs / 2)
    
    # 5. Adım: Karar ver
    passed = (p_value >= alpha)
    
    return (p_value, passed)