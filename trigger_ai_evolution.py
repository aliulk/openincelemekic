
import json
import os
import sys

# Log dosyası yolu
stats_file = 'logs/strategy_stats_persistent.json'

def trigger_evolution():
    print("🧬 AI STRATEJİSİ İÇİN ZORUNLU EVRİM TETİKLENİYOR...")
    
    # Mevcut istatistikleri oku veya yeni oluştur
    if os.path.exists(stats_file):
        with open(stats_file, 'r') as f:
            stats = json.load(f)
    else:
        stats = {}
        
    print(f"📊 Mevcut Durum: {stats.get('AI', 'Veri Yok')}")
    
    # SAHTE BAŞARISIZLIK ENJEKSİYONU
    # AI Stratejisini 'öldürüyoruz' ki yenisi (V3) doğsun.
    # Hedef Strateji: NEWS (Haber Sistemi)
    strategy_name = "NEWS"
    
    # Fake İstatistikler (Missed Opportunities)
    stats[strategy_name] = {
        'trades': 50,          # Yeterli işlem sayısı
        'wins': 5,             # Çok az kazanç
        'losses': 45,          # Çok fazla kayıp
        'profit': -5000.0,     # Büyük zarar
        # Bu istatistik %10 Win Rate verir ve %35 altı olduğu için EVRİM TETİKLENİR.
    }
    
    # Dosyayı kaydet
    with open(stats_file, 'w') as f:
        json.dump(stats, f, indent=4)
        
    print("✅ AI stratejisi 'BAŞARISIZ' olarak işaretlendi.")
    print("🚀 Bot bir sonraki kontrolünde bunu fark edip 'Otonom Kodlayıcı'yı devreye sokacak.")
    print("⚠️ Lütfen terminaldeki botu şimdi yeniden başlatın (Ctrl+C -> python main.py).")

if __name__ == "__main__":
    trigger_evolution()
