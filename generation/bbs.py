# PRNG-Tests/generation/bbs.py

import math

class BlumBlumShub:
    """
    Blum Blum Shub (BBS) Kriptografik PRNG implementasyonu.
    
    Bu sınıf, 1-bit üreten bir algoritmayı, 'next_int32()' 
    arayüzüne uyduran bir sarmalayıcıdır.
    """
    
    def __init__(self, seed):
        """
        Üreteci başlatır. p, q, M ve tohumu (x_0) ayarlar.
        """
        
        # --- 1. M'yi Ayarla ---
        # p ve q, p ≡ 3 (mod 4) ve q ≡ 3 (mod 4) koşullarını sağlayan
        # (Blum) asal sayıları olmalıdır.
        #
        # Test için (hızlı çalışması adına) küçük ama geçerli
        # Blum asallarını hardcode ediyoruz.
        # 7 % 4 = 3, 11 % 4 = 3 (Çok küçük, sadece demo için)
        # p = 7
        # q = 11
        
        # Daha iyi istatistiksel sonuçlar için daha büyük, 
        # önceden hesaplanmış asallar kullanalım:
        # 10007 % 4 = 3
        # 10039 % 4 = 3
        p = 10007
        q = 10039
        
        self.M = p * q # Modülüs
        
        # --- 2. Tohumu (x_0) Ayarla ---
        # Tohum x_0, M ile aralarında asal olmalıdır (gcd(x_0, M) == 1)
        # s = bizim 'SOURCE_SEED'imiz.
        s = seed
        
        # s, M ile aralarında asal olana kadar s'yi artıralım
        # (ve 0, 1 olmamasını garantileyelim)
        if s <= 1:
            s = 2
            
        while math.gcd(s, self.M) != 1:
            s += 1
            
        # Kriptografik standartlara göre ilk 'state' (x_0)
        # x_0 = s^2 mod M olmalıdır.
        # 'self.state', bizim 'x_i' değerimiz olacak.
        self.state = pow(s, 2, self.M) # (s**2) % M

    def _next_bit(self):
        """
        BBS algoritmasının 1 adımını çalıştırır ve 1 bit döndürür.
        Bu, sınıfın "özel" (private) metodudur.
        """
        
        # 1. Adım: x_i+1 = (x_i)^2 mod M
        self.state = pow(self.state, 2, self.M)
        
        # 2. Adım: Çıktı = x_i+1'in en anlamsız biti (LSB)
        # (Parity bit)
        return self.state % 2

    def next_int32(self):
        """
        'utils.py' tarafından beklenen 32-bit'lik sayıyı üretir.
        Bunu yapmak için _next_bit()'i 32 kez çağırır.
        """
        
        result_int = 0
        
        for i in range(32):
            # 1 bit al
            bit = self._next_bit()
            
            # Bu bit'i 32-bit'lik tamsayının doğru yerine "kaydır"
            # (bit << i): 
            # i=0 -> biti 0. pozisyona (en sağa) koy
            # i=1 -> biti 1. pozisyona koy
            # ...
            # i=31 -> biti 31. pozisyona (en sola) koy
            result_int |= (bit << i)
            
        return result_int