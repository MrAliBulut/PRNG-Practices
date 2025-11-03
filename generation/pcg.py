# PRNG-Tests/generation/pcg.py

class PCG32:
    """
    PCG (Permuted Congruential Generator) XSH-RR 32-bit varyantı.
    Bu algoritma 64-bit bir 'state' (durum) ve 64-bit bir 'increment'
    (akış belirleyici) kullanır.
    """
    
    # Python'da 64-bit tamsayılarla (unsigned) çalışmak için 
    # maskeleme (bitwise AND) yapacağız.
    _MASK_64 = 0xFFFFFFFFFFFFFFFF
    _MASK_32 = 0xFFFFFFFF
    
    # LCG adımı için standart PCG sabitleri
    _MULTIPLIER = 6364136223846793005
    # 'increment' değeri akış (stream) kimliğine göre belirlenir.
    # Bu, 'seed'den farklı bir kavramdır. Her 'increment' farklı bir
    # rastgele sayı dizisi üretir. Biz 0 numaralı akış için
    # standart 'increment' değerini kullanacağız.
    _INCREMENT = 1442695040888963407

    def __init__(self, seed):
        """
        Üreteci 'seed' ile başlatır.
        PCG'nin 'state'i 64-bit'tir.
        """
        # Bizim SOURCE_SEED'imiz 32-bit'lik alana sığsa da
        # algoritmanın 64-bit'lik bir state'i var.
        # Xorshift32'den ilk farkı bu.
        self.state = seed & self._MASK_64
        
        # 'increment' değerinin her zaman tek sayı olması gerekir.
        # Biz standart bir sabiti kullanıyoruz.
        self.increment = self._INCREMENT

    def next_int32(self):
        """
        Bir sonraki 32-bit'lik sözde rastgele tamsayıyı üretir.
        İki adımdan oluşur: 1. LCG ile 'state' güncelleme, 2. Çıktı permütasyonu.
        """
        
        old_state = self.state
        
        # 1. Adım: State Update (LCG)
        # 64-bit'lik LCG: state = (state * multiplier + increment) % 2**64
        # Python'da '& _MASK_64' ile 64-bit'lik davranışı sağlıyoruz.
        self.state = (old_state * self._MULTIPLIER + self.increment) & self._MASK_64
        
        # 2. Adım: Output Permutation (Çıktı Karıştırma - XSH-RR)
        # Bu kısım 'old_state' (LCG'den gelen ham çıktı) kullanılarak yapılır.
        
        # (old_state >> 18) ^ old_state : Xorshift High
        # (...) >> 27                 : Xorshift High
        xorshifted = (((old_state >> 18) ^ old_state) >> 27) & self._MASK_32
        
        # 'rot' (rotation) miktarı, 'old_state'in en üst 5 bitine göre belirlenir.
        rot = old_state >> 59 # 64-bit'lik sayının en üst 5 bitini alır
        
        # Döndürme (Rotation) işlemi:
        # (xorshifted >> rot) | (xorshifted << ((-rot) & 31))
        # Python'da negatif kaydırma çalışmadığı için ((-rot) & 31) hilesini kullanırız.
        # Bu, (32 - rot) % 32 ile aynı anlama gelir.
        
        result = (xorshifted >> rot) | (xorshifted << ((-rot) & 31))
        
        return result & self._MASK_32