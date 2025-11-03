# PRNG-Tests/generation/xorshift.py

class Xorshift32:
    """
    Xorshift32 PRNG'sinin manuel implementasyonu.
    Bu sınıf sadece algoritmanın kendisini ve durumunu (state) yönetir.
    Dosya okuma/yazma veya config ayarları bilmez.
    """
    
    def __init__(self, seed):
        """
        Üreteci başlatır (Seeding).
        'state' 0 (sıfır) olamaz.
        """
        # Gelen 'seed'i 32-bit'lik bir tamsayıya zorluyoruz (& 0xFFFFFFFF)
        self.state = seed & 0xFFFFFFFF 
        
        if self.state == 0:
            self.state = 0xBADBEEF # Sıfır olmasın
            
    def next_int32(self):
        """
        Bir sonraki 32-bit'lik sözde rastgele tamsayıyı üretir.
        """
        # Python'ın sınırsız tamsayılarını 32-bit'te tutmak için maskeleme
        x = self.state
        x ^= (x << 13) & 0xFFFFFFFF
        x ^= (x >> 17) & 0xFFFFFFFF
        x ^= (x << 5)  & 0xFFFFFFFF
        
        self.state = x
        return self.state

