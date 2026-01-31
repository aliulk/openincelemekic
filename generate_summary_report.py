"""
Özet Performans Raporu Oluşturucu
Kullanıcı için hızlı özet rapor
"""
import os
import re
import json
import sys
from datetime import datetime
from collections import defaultdict

if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

def generate_summary():
    """Hızlı özet rapor oluşturur"""
    
    print("\n" + "="*100)
    print("📊 HIZLI ÖZET RAPOR")
    print("="*100 + "\n")
    
    # 1. AÇIK POZİSYONLAR
    print("📦 AÇIK POZİSYONLAR:")
    print("-" * 100)
    try:
        with open('logs/position_states.json', 'r', encoding='utf-8') as f:
            positions = json.load(f)
        if positions:
            total = 0
            for symbol, data in positions.items():
                if isinstance(data, dict):
                    count = sum(len(v) if isinstance(v, list) else 0 for v in data.values())
                    if count > 0:
                        print(f"  ✅ {symbol}: {count} pozisyon")
                        total += count
            if total == 0:
                print("  ℹ️ Açık pozisyon yok")
            else:
                print(f"\n  📊 TOPLAM: {total} açık pozisyon")
        else:
            print("  ℹ️ Açık pozisyon yok")
    except:
        print("  ⚠️ Pozisyon durumu okunamadı")
    
    # 2. STRATEJİ DURUMU
    print("\n🎯 STRATEJİ DURUMU:")
    print("-" * 100)
    
    strategies = {
        'SOCIAL': 'logs/social_signal.log',
        'WHALE': 'logs/whale_signal.log',
        'POST_NEWS': 'logs/post_news_signal.log',
        'PRE_NEWS': 'logs/pre_news_signal.log',
        'AI_MAIN': 'logs/strategy_coordinator.log'
    }
    
    for name, log_file in strategies.items():
        if os.path.exists(log_file):
            # Son başarılı işlem
            with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                success_count = sum(1 for line in lines if 'BAŞARILI' in line or 'İŞLEM AÇILDI' in line)
                failed_count = sum(1 for line in lines if 'BAŞARISIZ' in line)
                signal_count = sum(1 for line in lines if 'SİNYAL' in line or 'SİNYALİ' in line)
            
            status = "✅ ÇALIŞIYOR" if success_count > 0 else "⚠️ SİNYAL VAR AMA İŞLEM YOK" if signal_count > 0 else "❌ PASİF"
            print(f"  {status} {name}: {signal_count} sinyal, {success_count} başarılı, {failed_count} başarısız")
        else:
            print(f"  ❌ {name}: Log dosyası yok")
    
    # 3. KRİTİK SORUNLAR
    print("\n⚠️ KRİTİK SORUNLAR:")
    print("-" * 100)
    
    # MT5 bağlantı sorunları
    mt5_errors = 0
    if os.path.exists('logs/execution.log'):
        with open('logs/execution.log', 'r', encoding='utf-8', errors='ignore') as f:
            mt5_errors = sum(1 for line in f if 'bağlantı' in line.lower() or 'order_check.*None' in line or 'terminal.*bağlı değil' in line)
    
    if mt5_errors > 0:
        print(f"  ❌ MT5 Bağlantı Sorunu: {mt5_errors} kez tespit edildi")
        print("     → MT5 terminal'in trade server'a bağlı olduğundan emin olun!")
    
    # Sosyal işlem başarısızlıkları
    social_failed = 0
    if os.path.exists('logs/social_signal.log'):
        with open('logs/social_signal.log', 'r', encoding='utf-8', errors='ignore') as f:
            social_failed = sum(1 for line in f if 'BAŞARISIZ' in line and 'SOSYAL' in line)
    
    if social_failed > 100:
        print(f"  ⚠️ Sosyal Strateji: {social_failed} başarısız işlem (çoğunlukla MT5 bağlantı sorunu)")
    
    # 4. SON BAŞARILI İŞLEMLER
    print("\n✅ SON BAŞARILI İŞLEMLER:")
    print("-" * 100)
    
    if os.path.exists('logs/social_signal.log'):
        with open('logs/social_signal.log', 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            success_lines = [l for l in lines if 'BAŞARILI' in l or 'İŞLEM AÇILDI' in l]
            if success_lines:
                print("  Son 5 başarılı sosyal işlem:")
                for line in success_lines[-5:]:
                    # Tarih ve sembol çıkar
                    match = re.search(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}).*?\[(\w+)\].*?(BTCUSDm|ETHUSDm|XAGUSDm|XAUUSDm|EURUSDm|GBPUSDm|USDJPYm)', line)
                    if match:
                        print(f"    • {match.group(1)} - {match.group(3)} ({match.group(2)})")
            else:
                print("  ℹ️ Son başarılı işlem bulunamadı")
    
    # 5. ÖNERİLER
    print("\n💡 ÖNERİLER:")
    print("-" * 100)
    
    if mt5_errors > 100:
        print("  1. ⚠️ MT5 bağlantı sorunu çok fazla!")
        print("     → MT5 terminal'i açın ve trade server'a bağlanın")
        print("     → Terminal'in 'Trade' butonunun aktif olduğundan emin olun")
    
    if social_failed > 100:
        print("  2. ⚠️ Sosyal strateji çok fazla başarısız işlem üretiyor")
        print("     → MT5 bağlantısını kontrol edin")
        print("     → Cooldown sürelerini kontrol edin")
    
    # Strateji aktivite kontrolü
    active_strategies = []
    for name, log_file in strategies.items():
        if os.path.exists(log_file):
            with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                recent = [l for l in lines[-100:] if 'SİNYAL' in l or 'İŞLEM' in l]
                if len(recent) > 5:
                    active_strategies.append(name)
    
    if len(active_strategies) < 3:
        print(f"  3. ⚠️ Sadece {len(active_strategies)} strateji aktif")
        print("     → Diğer stratejiler (WHALE, NEWS, ORDER_FLOW) pasif görünüyor")
        print("     → Log dosyalarını kontrol edin")
    
    print("\n" + "="*100)
    print("✅ Özet rapor tamamlandı!")
    print("="*100 + "\n")

if __name__ == "__main__":
    generate_summary()

