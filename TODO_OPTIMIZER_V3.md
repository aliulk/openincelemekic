
# 🧠 PROJECT: OTONOM OPTİMİZASYONCU (OPTIMIZER V3)

## 📌 Amaç
Mevcut `auto_optimizer.py` lineer matematiksel kurallarla çalışmaktadır. Amacımız, bunu OpenAI API destekli akıllı bir **"Baş Stratejist"** modülüne dönüştürmektir.

## 🛠️ Mimari Planı

### 1. Veri Besleme (Data Feed)
*   Bot, son X işlemin detaylı dökümünü (Giriş, Çıkış, SL/TP, Süre, MFI/RSI durumu vb.) bir dosyada toplayacak.
*   Bu dosya `optimizer_input.json` olarak hazırlanacak.

### 2. Yapay Zeka Analisti (The Brain)
*   Yeni bir sınıf: `AiOptimizerV3`
*   Görevi: `optimizer_input.json` dosyasını okuyup OpenAI'ya göndermek.
*   Prompt: 
    > "Sen uluslararası bir hedge fonu risk yöneticisisin. Aşağıdaki işlem geçmişine bak ve 'neden kaybettiğimizi' analiz et. Sadece SL/TP ile oynama, gerekirse işlem saatlerini veya indikatör hassasiyetlerini değiştir."

### 3. Dinamik Ayar Mekanizması (Action)
*   AI'dan gelen JSON yanıtını alıp, `config.py` veya `symbol_params.json` dosyasını güncelleyecek.
*   Örnek Çıktı:
    ```json
    {
      "XAUUSD": {
        "action": "INCREASE_SL",
        "value": 4.5,
        "reason": "Altın volatilitesi %30 arttı, eski stoplar patlıyor."
      }
    }
    ```

## 🗓️ Yapılacaklar Listesi
- [ ] `logs/trade_history_detailed.json` oluştur (Daha fazla veri içermeli).
- [ ] `modules/ai_optimizer_v3.py` iskeletini oluştur.
- [ ] OpenAI API entegrasyonunu `strategy_evolver.py`'den kopyala.
- [ ] Güvenlik Kilidi: AI'ın saçma sapan (örneğin %50 Risk) ayarlar yapmasını engelleyecek bir `Validator` katmanı ekle.

## 🚀 Hedef
Botun sadece stratejilerini değil, **kendi kendini yönetme kurallarını** da otonomlaştırmak.
