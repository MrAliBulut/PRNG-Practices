# PRNG-Tests/tests/random_excursions_variant.py

import numpy as np
from scipy.special import erfc

def random_excursions_variant_test(bit_sequence, alpha):
    """
    NIST SP 800-22, Bölüm 2.15: Random Excursions Variant Test.
    Rastgele yürüyüşteki "döngü"ler boyunca her bir durumun
    toplam ziyaret sayısını analiz eder.
    
    Bu test ON SEKİZ adet p-değeri döndürür.
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi.
    
    Returns:
        list: 18 adet (p_value, passed) tuple'ı içeren liste
    """
    
    n = len(bit_sequence)
    
    # 1. Adım: (0, 1) dizisini (-1, +1) dizisine dönüştür
    x_i = np.where(bit_sequence == 0, -1, 1)
    
    # 2. Adım: Kümülatif toplamı (rastgele yürüyüşü) hesapla
    S = np.cumsum(x_i)
    
    # 3. Adım: Döngüleri bulmak için S' oluştur (başına ve sonuna 0 ekle)
    S_augmented = np.concatenate(([0], S, [0]))
    
    # 4. Adım: Döngülerin (0'a dönüşlerin) indekslerini bul
    zero_indices = np.where(S_augmented == 0)[0]
    
    # 5. Adım: Toplam döngü sayısını (J) hesapla
    J = len(zero_indices) - 1
    
    # 6. Adım: Ön Koşul Kontrolü (Aynen 2.14'teki gibi)
    if J < 500:
        print(f"UYARI (Random Excursions Variant): Döngü sayısı {J} < 500. Test atlanıyor.")
        # 18 testin hepsini 'FAIL' olarak işaretle
        return [(0.0, False)] * 18
        
    # 7. Adım: 18 durum (state) için toplam ziyaret sayaçlarını (v_x(J)) hazırla
    states = list(range(-9, 0)) + list(range(1, 10)) # -9..-1 ve 1..9
    visit_counts = {x: 0 for x in states} # { -9: 0, -8: 0, ... }
    
    # 8. Adım: Tüm J döngüyü gez
    for i in range(J):
        # Bu döngünün S' içindeki dilimini al
        cycle = S_augmented[zero_indices[i] + 1 : zero_indices[i+1]]
        
        # 9. Adım: 18 durumun her biri için bu döngüdeki ziyaretleri say
        #          ve genel toplama ekle
        for state in states:
            count_in_cycle = np.count_nonzero(cycle == state)
            visit_counts[state] += count_in_cycle
            
    # 10. Adım: 18 durum için 18 p-değeri hesapla
    results = []
    
    for state in states:
        v_x_J = visit_counts[state] # Gözlemlenen toplam ziyaret
        abs_x = abs(state)
        
        # Formül 2.15.2
        # p_value = erfc( |v_x(J) - J| / sqrt(2 * J * (4*|x| - 2)) )
        
        numerator = np.abs(v_x_J - J)
        denominator = np.sqrt(2.0 * J * (4 * abs_x - 2))
        
        if denominator == 0:
            # (4*|x|-2) asla 0 olmaz, J < 500'de kontrol edildi
            p_value = 0.0
        else:
            p_value = erfc(numerator / denominator)
            
        passed = (p_value >= alpha)
        results.append((p_value, passed))
        
    return results