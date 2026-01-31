
import openai
import config
import time
import sys

def test_connection():
    print("📡 OpenAI Bağlantı Testi Başlatılıyor...")
    
    # API Key Kontrolü
    api_key = getattr(config, 'OPENAI_API_KEY', None)
    if not api_key:
        print("❌ HATA: config.py içinde OPENAI_API_KEY bulunamadı!")
        return

    print(f"🔑 API Key Mevcut: {api_key[:5]}...{api_key[-4:]}")
    
    # Client Oluşturma
    client = openai.OpenAI(api_key=api_key)
    
    # Test Mesajı
    try:
        start_time = time.time()
        print("⏳ Mesaj gönderiliyor: 'Merhaba, otonom kodlama sistemi için hazır mısın?'")
        
        response = client.chat.completions.create(
            model="gpt-4", # veya config'deki model
            messages=[
                {"role": "system", "content": "Sen yetenekli bir Python kodlama asistanısın. Kısa ve net cevap ver."},
                {"role": "user", "content": "Merhaba AI! Şu an sesimi duyuyor musun ve karmaşık bir kod yazmaya hazır mısın? (Evet/Hayır ve kısa bir motivasyon cümlesi kur)."}
            ],
            max_tokens=50
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        reply = response.choices[0].message.content
        model_used = response.model
        
        print("\n" + "="*40)
        print("✅ BAĞLANTI BAŞARILI!")
        print("="*40)
        print(f"🤖 Cevap Veren Model: {model_used}")
        print(f"⏱️ Gecikme (Ping): {duration:.2f} saniye")
        print(f"💬 AI Cevabı: \"{reply}\"")
        print("="*40 + "\n")
        
        print("Tavsiye: Eğer cevap geldiyse sistem çalışıyordur. Önceki boş kod sorunu bağlantıdan değil, 'Prompt' yetersizliğinden (AI'ın üşenmesi) kaynaklanmıştır.")

    except Exception as e:
        print("\n" + "="*40)
        print("❌ BAĞLANTI HATASI!")
        print("="*40)
        print(f"Hata Detayı: {e}")
        print("Lütfen API Key'inizi ve internet bağlantınızı kontrol edin.")

if __name__ == "__main__":
    test_connection()
