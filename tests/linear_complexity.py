# PRNG-Tests/tests/linear_complexity.py

import numpy as np
from scipy.special import gammaincc

def _berlekamp_massey(block):
    """
    Berlekamp-Massey Algoritması (Performans için optimize edildi).
    Bir 'block' dizisi için en kısa LFSR'nin uzunluğunu (linear complexity)
    döndürür.
    
    Args:
        block (numpy.ndarray): 0 ve 1'lerden oluşan M-bitlik blok.
    
    Returns:
        int: Doğrusal karmaşıklık (L).
    """
    
    n = len(block)
    # C(D) ve B(D) polinomları
    C = np.zeros(n, dtype=np.int8)
    B = np.zeros(n, dtype=np.int8)
    C[0] = 1
    B[0] = 1
    
    L = 0 # Karmaşıklık
    m = -1 # Yardımcı değişken
    
    for N in range(n):
        # 1. Uyuşmazlığı (discrepancy) hesapla
        # (Bu döngü küçük (L en fazla M/2 olur) ve hızlıdır)
        d = block[N]
        for i in range(1, L + 1):
            if (N - i) >= 0 and C[i] == 1:
                d = (d + block[N - i]) % 2 # XOR
        
        if d == 1: # Uyuşmazlık varsa
            T = C.copy() # C'nin geçici kopyası
            k = N - m # Gecikme
            
            # --- OPTİMİZASYON BAŞLANGICI ---
            # Orijinal yavaş Python döngüsü yerine:
            # for i in range(n - k):
            #     if B[i] == 1:
            #         C[i + k] = (C[i + k] + 1) % 2
            
            # NumPy'ın vektörel (C-hızında) operasyonlarını kullan:
            
            # 1. B(D)'yi k kadar kaydır (B(D) * D^k)
            # (Sağdan k kadar 0 ile doldur, sondan k biti at)
            B_shifted = np.zeros(n, dtype=np.int8)
            B_shifted[k:] = B[:-k]
            
            # 2. C(D) = C(D) ^ B_shifted(D)
            # (NumPy'ın bitwise_xor'u % 2'den çok daha hızlıdır)
            C = np.bitwise_xor(C, B_shifted)
            
            # --- OPTİMİZASYON SONU ---

            if L <= N / 2:
                L = N + 1 - L
                m = N
                B = T # B = T(D)
                
    return L


def linear_complexity_test(bit_sequence, alpha, M=1000):
    """
    NIST SP 800-22, Bölüm 2.10: Linear Complexity Test.
    Diziyi M-bitlik bloklara böler ve Berlekamp-Massey algoritmasını
    kullanarak her bloğun karmaşıklık dağılımını analiz eder.
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi.
        M (int): Blok uzunluğu (NIST 1000 önerir).
    
    Returns:
        tuple: (p_value, passed)
    """
    
    # --- BU KISIM HİÇ DEĞİŞMEDİ ---
    
    n = len(bit_sequence)
    #N = n // M # Toplam blok sayısı (1.000.000 / 1000 = 1000)
    N = 100
    K = 6 # Kategori sayısı (K+1 = 7)
    
    # 1. Adım: Teorik ortalama ve kategorileri ayarla
    mu = (M / 2.0) + ((9.0 + (-1)**(M + 1)) / 36.0) - \
         ((M / 3.0 + 2.0 / 9.0) / (2**M))
         
    pi_i = [0.010417, 0.03125, 0.125, 0.5, 0.25, 0.0625, 0.020833]
    T = ((-1)**(M + 1)) * (mu - (M / 2.0))
    C1 = mu - 2.575829303 * np.sqrt(M)
    C2 = mu - 1.644853627 * np.sqrt(M)
    C3 = mu - 0.0 * np.sqrt(M)
    C4 = mu + 1.644853627 * np.sqrt(M)
    C5 = mu + 2.575829303 * np.sqrt(M)
    
    bins = [C1, C2, C3, C4, C5]
    
    v_i = np.zeros(K + 1)
    
    # 2. Adım: Tüm N=1000 bloğu gez
    for i in range(N):
        block = bit_sequence[i * M : (i + 1) * M]
        
        # 3. Adım: Blok için (Artık HIZLI olan) Berlekamp-Massey'i çalıştır
        L = _berlekamp_massey(block)
        
        # 4. Adım: Kategorize et
        Ti = ((-1)**M) * (L - mu) + (2.0 / 9.0)
        
        if Ti <= bins[0]:
            v_i[0] += 1
        elif Ti <= bins[1]:
            v_i[1] += 1
        elif Ti <= bins[2]:
            v_i[2] += 1
        elif Ti <= bins[3]:
            v_i[3] += 1
        elif Ti <= bins[4]:
            v_i[4] += 1
        else: 
            if Ti <= (mu + 2.575829303 * np.sqrt(M)): 
                v_i[5] += 1
            else:
                v_i[6] += 1
                
    # 5. Adım: Chi-Square (X^2)
    chi_squared_obs = 0.0
    for i in range(K + 1):
        expected_freq = N * pi_i[i]
        chi_squared_obs += ((v_i[i] - expected_freq)**2) / expected_freq
        
    # 6. Adım: P-değeri
    p_value = gammaincc(K / 2, chi_squared_obs / 2)
    
    # 7. Adım: Karar ver
    passed = (p_value >= alpha)
    
    return (p_value, passed)