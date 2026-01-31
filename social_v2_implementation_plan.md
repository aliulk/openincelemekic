# Social V2 (Anlatı Avcısı) Uygulama Planı

## Hedef
Sosyal Stratejiyi, bot spam'lerini filtreleyen ve yüksek hızlı viral trendleri ("Viral Hız") tespit eden bir "Anlatı Avcısı" (Narrative Hunter) uygulayerek V2'ye yükseltmek.

## Önerilen Değişiklikler

### 1. `modules/social_signal_v2.py` Oluşturulması
- **Sınıf:** `SocialSignalV2`
- **Yeni Mantık:**
    - **Spam Filtresi:** < 100 takipçisi olan veya genel anahtar kelimeler ("airdrop", "giveaway" vb.) içeren hesapları yoksay.
    - **Viral Hız (Viral Velocity):** `(Yeni Gönderiler / 10 dakika)` hesapla. Eğer hız > Eşik (ör. 50 gönderi/10dk) ise, UYARI tetikle.
    - **Anlatı Puanlama:** `Puan = (Duygu * Hız) - Spam_Cezası`.
- **Yürütme:**
    - Binance V2 gibi bağımsız yürütme.
    - Yorum Etiketi: `AG-SOC-V2`.

### 2. Entegrasyon
- `main.py` dosyasına ekle.
- Paralel döngüde çalıştır.

## Doğrulama
- `social_manager` içinde viral bir artış simüle et.
- `SocialSignalV2` stratejisinin işlem tetikleyip tetiklemediğini kontrol et.
