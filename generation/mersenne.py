# PRNG-Tests/generation/mersenne.py

import random

class MersenneTwister:
    """
    Python'un yerleşik Mersenne Twister (MT19937) üretecini
    bizim projemizin arayüzüne (next_int32) uyarlayan bir sarmalayıcı (wrapper) sınıf.
    """
    
    def __init__(self, seed):
        """
        Üreteci başlatır.
        
        ÖNEMLİ: Python'un 'random' modülü global (genel) bir 'state'
        kullanır. Biz bu global state'i bozmamak için 'random.Random()'
        ile bu üretecin kendi 'instance'ını (kopyasını) oluşturuyoruz.
        Böylece bu sınıf, programın başka yerindeki 'random' 
        kullanımlarını etkilemez.
        """
        # Her sınıf örneği, 'seed' ile başlatılmış kendi
        # bağımsız üretecine sahip olur.
        self.generator = random.Random(seed)
        
        # 32-bit (unsigned) tamsayılar için maske
        self._MASK_32 = 0xFFFFFFFF

    def next_int32(self):
        """
        Bir sonraki 32-bit'lik sözde rastgele tamsayıyı üretir.
        
        'random.getrandbits(k)' metodu, k-bit uzunluğunda rastgele
        bir tamsayı döndürmenin en verimli yoludur.
        """
        # Bizim standardımız 32-bit'lik (unsigned) tamsayılar üretmekti.
        # random.getrandbits(32) tam olarak bunu yapar.
        return self.generator.getrandbits(32)