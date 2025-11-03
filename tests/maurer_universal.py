# PRNG-Tests/tests/maurer_universal.py

import numpy as np
from scipy.special import erfc

def _bits_to_int(bits, L):
    """
    Bir L-bitlik NumPy dizisini (örn: [1, 0, 1])
    bir tamsayıya (örn: 5) dönüştüren yardımcı fonksiyon.
    """
    # Bu, (bits * [4, 2, 1]).sum() işlemini yapar
    powers_of_2 = 2**np.arange(L - 1, -1, -1)
    return np.dot(bits, powers_of_2)

def maurer_universal_test(bit_sequence, alpha):
    """
    NIST SP 800-22, Bölüm 2.9: Maurer's "Universal Statistical" Test.
    Dizinin L-bitlik bloklara dayalı olarak sıkıştırılabilirliğini ölçer.
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi.
    
    Returns:
        tuple: (p_value, passed)
    """
    
    n = len(bit_sequence)
    
    # --- Test Parametreleri (Örnek 2.9.4'e göre) ---
    # n=1.000.000 için L=7 önerilir.
    L = 7 
    
    # Toplam blok sayısı
    num_blocks = n // L
    
    # Q = Eğitim bloklarının sayısı (10 * 2^L)
    Q = 10 * (2**L) # 10 * 128 = 1280
    
    # K = Test bloklarının sayısı (Toplam - Eğitim)
    K = num_blocks - Q # (1.000.000 // 7) - 1280 = 142857 - 1280 = 141577
    
    # L=7 için teorik beklenen değer ve varyans
    #
    expected_value = 6.1962507
    variance = 2.954
    std_dev = np.sqrt(variance)
    # --- End Parametreler ---
    
    if num_blocks < Q + K:
        # Bu, dizinin test için yeterince uzun olmadığını gösterir
        # (Bizim 1M bit dizimiz bu koşulu sağlar)
        print(f"HATA (Maurer): Dizi L={L} için çok kısa.")
        return (0.0, False)

    # 1. Adım: Her L-bitlik desenin son görüldüğü yeri
    #           (blok indeksi) tutan tabloyu oluştur
    table = np.zeros(2**L, dtype=np.int32)
    
    # 2. Adım: Eğitim Aşaması (İlk Q=1280 bloğu tara)
    for i in range(Q): # 0'dan 1279'a
        block = bit_sequence[i * L : (i + 1) * L]
        idx = _bits_to_int(block, L)
        table[idx] = i + 1 # Bloklar 1-indekslidir
        
    # 3. Adım: Test Aşaması (Kalan K=141577 bloğu tara)
    sum_log_dist = 0.0
    for i in range(Q, num_blocks): # 1280'den 142856'ya
        block = bit_sequence[i * L : (i + 1) * L]
        idx = _bits_to_int(block, L)
        
        # Bu deseni en son nerede gördük?
        last_occurrence = table[idx]
        
        # Mesafeyi (blok sayısı olarak) hesapla
        distance = (i + 1) - last_occurrence
        
        # Mesafenin logaritmasını toplama ekle
        sum_log_dist += np.log2(distance)
        
        # Tabloyu mevcut konumla güncelle
        table[idx] = i + 1
        
    # 4. Adım: Test istatistiğini ve p-değerini hesapla
    fn = sum_log_dist / K # Gözlemlenen ortalama
    
    # C = (fn - expected_value) / ( (std_dev * sqrt(2)) / sqrt(K) )
    # Formül 2.9.2'ye göre:
    C = (fn - expected_value) / (std_dev * np.sqrt(2 / K))
    
    p_value = erfc(np.abs(C) / np.sqrt(2))
    
    # 5. Adım: Karar ver
    passed = (p_value >= alpha)
    
    return (p_value, passed)