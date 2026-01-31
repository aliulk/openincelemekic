# Chaos V2 (Volatilite Sörfçüsü) Uygulama Planı

## Hedef
Kaos Stratejisini, dinamik volatilite bantlarını kullanarak özellikle yüksek volatilite ortamlarını (ör. haber sonrası, piyasa açılışı) hedefleyecek şekilde V2'ye yükseltmek.

## Önerilen Değişiklikler

### 1. `modules/chaos_trading_v2.py` Oluşturulması
- **Sınıf:** `ChaosTradingV2`
- **Mantık:**
    - **Volatilite Kontrolü:** ATR(14) > Hareketli Ortalama(ATR, 50). Yalnızca volatilite genişlediğinde işlem yapar.
    - **Dinamik Bantlar:** Bollinger Bantları (Periyot 20, Sapma 2.5).
    - **Strateji:**
        - **Kırılım (Breakout):** Kapanış > Üst Bant + Hacim Artışı (Trend Takibi).
        - **Dönüş (Reversal):** Kapanış > Üst Bant + RSI > 80 (Hareketi Soldur/Tersine Oyna).
- **Yürütme:** Bağımsız.
- **Yorum Etiketi:** `AG-CHAOS-V2`.

### 2. Entegrasyon
- `main.py` dosyasına ekle.

## Doğrulama
- Kod kontrolü ve entegrasyon.
