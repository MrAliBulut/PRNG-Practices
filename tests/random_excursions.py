# PRNG-Tests/tests/random_excursions.py

import numpy as np
from scipy.special import gammaincc

#
# Her durum (x) için 6 kategorinin (0, 1, 2, 3, 4, 5+) 
# teorik olasılıkları (pi_k_x)
THEORETICAL_PROBS = {
    -4: [0.0000000000, 0.0000000000, 0.0000000000, 0.0000000000, 0.0000000000, 0.0000000000], # Dökümanda yok, yer tutucu
    -3: [0.0000000000, 0.0000000000, 0.0000000000, 0.0000000000, 0.0000000000, 0.0000000000], # Dökümanda yok, yer tutucu
    -2: [0.0000000000, 0.0000000000, 0.0000000000, 0.0000000000, 0.0000000000, 0.0000000000], # Dökümanda yok, yer tutucu
    -1: [0.2721323631, 0.1343132007, 0.0833777558, 0.0573574136, 0.0416398818, 0.4111793850],
     1: [0.2721323631, 0.1343132007, 0.0833777558, 0.0573574136, 0.0416398818, 0.4111793850],
     2: [0.5000000000, 0.1250000000, 0.0625000000, 0.0312500000, 0.0156250000, 0.2656250000],
     3: [0.6666666667, 0.1111111111, 0.0370370370, 0.0123456790, 0.0041152263, 0.1687242798],
     4: [0.7500000000, 0.0625000000, 0.0156250000, 0.0039062500, 0.0009765625, 0.1669921875],
}
# Not: Döküman simetriden dolayı sadece x > 0 için olasılık verir.
# Biz de x = -1 için x = 1'in, x = -2 için x = 2'nin vb. 
# olasılıklarını kullanacağız.
THEORETICAL_PROBS[-1] = THEORETICAL_PROBS[1]
THEORETICAL_PROBS[-2] = THEORETICAL_PROBS[2]
THEORETICAL_PROBS[-3] = THEORETICAL_PROBS[3]
THEORETICAL_PROBS[-4] = THEORETICAL_PROBS[4]


def random_excursions_test(bit_sequence, alpha):
    """
    NIST SP 800-22, Bölüm 2.14: Random Excursions Test.
    Rastgele yürüyüşteki "döngü"lerin içindeki durum ziyaretlerini analiz eder.
    
    Bu test SEKİZ adet p-değeri döndürür.
    
    Args:
        bit_sequence (numpy.ndarray): 0 ve 1'lerden oluşan bit dizisi.
        alpha (float): Karar için kullanılacak anlamlılık seviyesi.
    
    Returns:
        list: 8 adet (p_value, passed) tuple'ı içeren liste
    """
    
    n = len(bit_sequence)
    
    # 1. Adım: (0, 1) dizisini (-1, +1) dizisine dönüştür
    x_i = np.where(bit_sequence == 0, -1, 1)
    
    # 2. Adım: Kümülatif toplamı (rastgele yürüyüşü) hesapla
    S = np.cumsum(x_i)
    
    # 3. Adım: Döngüleri bulmak için 0'ları da içeren bir S' oluştur
    # Başına ve sonuna 0 ekleyerek tüm döngülerin 0'da başlayıp
    # 0'da bittiğini garanti altına al.
    S_augmented = np.concatenate(([0], S, [0]))
    
    # 4. Adım: Döngülerin (0'a dönüşlerin) indekslerini bul
    zero_indices = np.where(S_augmented == 0)[0]
    
    # 5. Adım: Toplam döngü sayısını (J) hesapla
    J = len(zero_indices) - 1
    
    # 6. Adım: Ön Koşul Kontrolü
    # 1M bitlik dizi için 500'den az döngü varsa, test geçersizdir
    if J < 500:
        print(f"UYARI (Random Excursions): Döngü sayısı {J} < 500. Test atlanıyor.")
        # 8 testin hepsini 'FAIL' olarak işaretle
        return [(0.0, False)] * 8

    # 7. Adım: Her durum (x) ve her kategori (k) için sayaçları (v_k_x) hazırla
    # 8 durum (-4...-1, 1...4) ve 6 kategori (0, 1, 2, 3, 4, 5+)
    K = 6
    states = [-4, -3, -2, -1, 1, 2, 3, 4]
    v_k_x = np.zeros((len(states), K), dtype=np.int32)
    
    # 8. Adım: Tüm J döngüyü gez
    for i in range(J):
        # Bu döngünün S' içindeki dilimini al (0'lar hariç)
        cycle = S_augmented[zero_indices[i] + 1 : zero_indices[i+1]]
        
        # 9. Adım: 8 durumun her biri için bu döngüyü analiz et
        for s_idx, state in enumerate(states):
            # Döngüde 'state'in kaç kez geçtiğini say
            count = np.count_nonzero(cycle == state)
            
            # Sayımı kategorize et (0, 1, 2, 3, 4, 5+)
            if count == 0:
                v_k_x[s_idx, 0] += 1
            elif count == 1:
                v_k_x[s_idx, 1] += 1
            elif count == 2:
                v_k_x[s_idx, 2] += 1
            elif count == 3:
                v_k_x[s_idx, 3] += 1
            elif count == 4:
                v_k_x[s_idx, 4] += 1
            else: # count >= 5
                v_k_x[s_idx, 5] += 1

    # 10. Adım: 8 durum için 8 Chi-Square testi yap ve p-değerlerini topla
    results = []
    
    for s_idx, state in enumerate(states):
        chi_squared_obs = 0.0
        pi_k = THEORETICAL_PROBS[state]
        
        # 11. Adım: Chi-Square'i hesapla
        # X^2 = SUM [ (v_k_x[k] - J * pi_k)^2 / (J * pi_k) ]
        for k in range(K):
            expected_freq = J * pi_k[k]
            if expected_freq == 0:
                # Olasılık 0 ise (x=-4..-2 için), 
                # ve gözlemlenen de 0 ise bu terim 0'dır
                if v_k_x[s_idx, k] == 0:
                    chi_squared_obs += 0
                else:
                    # Gözlemlenen 0 değilse, sonsuz sapma var demektir
                    chi_squared_obs = np.inf
                    break
            else:
                chi_squared_obs += ((v_k_x[s_idx, k] - expected_freq)**2) / expected_freq
        
        # 12. Adım: P-değerini hesapla
        # Serbestlik derecesi K-1 = 6-1 = 5
        # p_value = igamc( (K-1)/2, X^2 / 2 )
        if chi_squared_obs == np.inf:
            p_value = 0.0
        else:
            p_value = gammaincc(2.5, chi_squared_obs / 2)
            
        passed = (p_value >= alpha)
        results.append((p_value, passed))
        
    return results