from PIL import Image
import os

def text_to_binary(text):
    """Metni binary'ye çevir"""
    return ''.join(format(ord(char), '08b') for char in text)

def binary_to_text(binary):
    """Binary'yi metne çevir"""
    chars = []
    for i in range(0, len(binary), 8):
        byte = binary[i:i+8]
        if len(byte) == 8:
            chars.append(chr(int(byte, 2)))
    return ''.join(chars)

def embed_password_in_image(image_path, password, output_path):

    try:
        img = Image.open(image_path)
        img = img.convert('RGB')
        width, height = img.size
        
        # Uzunluk bilgisini ekle (32 bit)
        password_length = len(password)
        length_binary = format(password_length, '032b')
        
        # Parola binary'si
        password_binary = text_to_binary(password)
        
        # Toplam binary: uzunluk + parola
        total_binary = length_binary + password_binary
        
        max_bits = width * height * 3  # Her RGB kanalına 1 bit
        
        if len(total_binary) > max_bits:
            print(f"[STEGO ERROR] Görüntü çok küçük! Maks {max_bits} bit, gerekli {len(total_binary)} bit")
            return False
        
        pixels = list(img.getdata())
        new_pixels = []
        
        binary_idx = 0
        for pixel in pixels:
            r, g, b = pixel
            new_pixel = [r, g, b]
            
            # Her renk kanalının LSB'sine bir bit sakla
            for channel_idx in range(3):
                if binary_idx < len(total_binary):
                    bit = int(total_binary[binary_idx])
                    # LSB'yi değiştir
                    new_pixel[channel_idx] = (new_pixel[channel_idx] & 0xFE) | bit
                    binary_idx += 1
            
            new_pixels.append(tuple(new_pixel))
            
            if binary_idx >= len(total_binary):
                # Geri kalan pikselleri olduğu gibi ekle
                new_pixels.extend(pixels[len(new_pixels):])
                break
        
        new_img = Image.new('RGB', (width, height))
        new_img.putdata(new_pixels)
        new_img.save(output_path, 'PNG')
        
        print(f"[STEGO]  Parola görüntüye gömüldü: {output_path}")
        return True
        
    except Exception as e:
        print(f"[STEGO ERROR] Gömme hatası: {e}")
        import traceback
        traceback.print_exc()
        return False

def extract_password_from_image(image_path):

    try:
        img = Image.open(image_path)
        img = img.convert('RGB')
        
        pixels = list(img.getdata())
        binary_data = ''
        
        # Her pikselden LSB bitlerini çıkart
        for pixel in pixels:
            for color_value in pixel:
                bit = str(color_value & 1)
                binary_data += bit
        
        # Önce uzunluk bilgisini oku (ilk 32 bit)
        if len(binary_data) < 32:
            print("[STEGO ERROR] Yetersiz veri!")
            return None
        
        length_binary = binary_data[:32]
        
        try:
            password_length = int(length_binary, 2)
        except ValueError as e:
            print(f"[STEGO ERROR] Uzunluk binary'si integer'a çevrilemedi: {e}")
            return None
        
        # Geçerlilik kontrolü
        if password_length <= 0 or password_length > 1000:
            print(f"[STEGO ERROR] Geçersiz parola uzunluğu: {password_length}")
            return None
        
        # Parola binary'sini çıkart
        password_bits = password_length * 8
        start_idx = 32  # Uzunluk bilgisinden sonra
        end_idx = start_idx + password_bits
        
        if end_idx > len(binary_data):
            print(f"[STEGO ERROR] Yetersiz veri! Gerekli: {end_idx}, Mevcut: {len(binary_data)}")
            return None
        
        password_binary = binary_data[start_idx:end_idx]
        password = binary_to_text(password_binary)
        
        print(f"[STEGO]  Parola görüntüden çıkarıldı (uzunluk: {len(password)})")
        return password
        
    except Exception as e:
        print(f"[STEGO ERROR] Çıkarma hatası: {e}")
        import traceback
        traceback.print_exc()
        return None

def save_image_for_server(image_data, output_path):

    try:
        with open(output_path, 'wb') as f:
            f.write(image_data)
        return True
    except Exception as e:
        print(f"[STEGO ERROR] Görüntü kaydetme hatası: {e}")
        return False
