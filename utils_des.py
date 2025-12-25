from Crypto.Cipher import DES
from Crypto.Util.Padding import pad, unpad
import base64

def ensure_bytes(data):
    """Veriyi byte formatına çevirir."""
    if isinstance(data, str):
        return data.encode('utf-8')
    return data

def encrypt_message(key, plaintext):
    """
    DES algoritması ile metni şifreler.
    - key: 8 byte uzunluğunda anahtar
    - plaintext: Şifrelenecek metin
    - return: Base64 formatında şifreli metin
    """
    try:
        # Anahtar ve metni byte formatına çevir
        key_bytes = ensure_bytes(key)
        data_bytes = ensure_bytes(plaintext)

        # DES nesnesi oluştur (ECB modu kullanım kolaylığı için seçilmiştir)
        cipher = DES.new(key_bytes, DES.MODE_ECB)
        
        # PKCS7 ile veriyi 8 byte'ın katı olacak şekilde doldur
        padded_data = pad(data_bytes, DES.block_size)
        
        # Şifrele
        encrypted_bytes = cipher.encrypt(padded_data)
        
        # Ağ üzerinden gönderim için Base64'e çevir ve string olarak dön
        return base64.b64encode(encrypted_bytes).decode('utf-8')
    except Exception as e:
        print(f"Encryption Error: {e}")
        return None

def decrypt_message(key, encrypted_text):
    """
    DES algoritması ile şifreli metni çözer.
    - key: 8 byte uzunluğunda anahtar
    - encrypted_text: Base64 formatında şifreli metin
    - return: Çözülmüş yalın metin
    """
    try:
        # Anahtarı byte formatına çevir
        key_bytes = ensure_bytes(key)
        
        # Base64 formatındaki metni byte'a geri çevir
        encrypted_bytes = base64.b64decode(encrypted_text)
        
        # DES nesnesi oluştur
        cipher = DES.new(key_bytes, DES.MODE_ECB)
        
        # Şifreyi çöz
        decrypted_padded = cipher.decrypt(encrypted_bytes)
        
        # PKCS7 dolgusunu kaldır
        decrypted_bytes = unpad(decrypted_padded, DES.block_size)
        
        # Byte verisini tekrar string (metin) yap
        return decrypted_bytes.decode('utf-8')
    except Exception as e:
        print(f"Decryption Error: {e}")
        raise e # Hata durumunda UI'da hata görünmesi için