"""
Strateji Performans Analiz Scripti
Logları ve raporları analiz edip özet rapor oluşturur
"""
import os
import re
import json
import sys
from datetime import datetime, timedelta
from collections import defaultdict
import pandas as pd

# Windows terminal encoding sorunu için
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

def analyze_log_file(log_path, patterns):
    """Log dosyasını analiz eder ve pattern'lere göre sayıları döndürür"""
    results = defaultdict(int)
    errors = []
    
    if not os.path.exists(log_path):
        return results, errors
    
    try:
        with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                for pattern_name, pattern in patterns.items():
                    if re.search(pattern, line, re.IGNORECASE):
                        results[pattern_name] += 1
                
                # Hata tespiti
                if 'ERROR' in line or '❌' in line or 'BAŞARISIZ' in line:
                    errors.append(line.strip())
    except Exception as e:
        print(f"⚠️ {log_path} okunamadı: {e}")
    
    return results, errors

def analyze_strategy_performance():
    """Tüm strateji loglarını analiz eder"""
    
    print("=" * 100)
    print("📊 STRATEJİ PERFORMANS ANALİZ RAPORU")
    print("=" * 100)
    print(f"📅 Analiz Zamanı: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Strateji log dosyaları ve pattern'leri
    strategy_logs = {
        'SOCIAL': {
            'file': 'logs/social_signal.log',
            'patterns': {
                'sinyal_üretildi': r'SOSYAL SİNYAL|CONTRARIAN.*SİNYAL',
                'işlem_açıldı': r'SOSYAL İŞLEM.*GÖNDERİLİYOR|SOSYAL İŞLEM.*BAŞARILI',
                'işlem_başarısız': r'SOSYAL İŞLEM.*BAŞARISIZ|execute_order False',
                'cooldown': r'SOSYAL COOLDOWN',
                'pozisyon_var': r'SOSYAL POZİSYON.*açık pozisyon',
                'extreme_fear': r'AŞIRI KORKU|Extreme Fear',
                'extreme_greed': r'AŞIRI AÇGÖZLÜLÜK|Extreme Greed'
            }
        },
        'WHALE': {
            'file': 'logs/whale_signal.log',
            'patterns': {
                'sinyal_üretildi': r'WHALE.*SİNYAL|BALİNA.*SİNYAL',
                'işlem_açıldı': r'WHALE İŞLEM.*GÖNDERİLİYOR|BALİNA İŞLEM.*BAŞARILI',
                'işlem_başarısız': r'WHALE İŞLEM.*BAŞARISIZ|BALİNA İŞLEM.*BAŞARISIZ',
                'yoksayıldı': r'BALİNA YOKSAYILDI',
                'whale_alert': r'WHALE ALERT|🐋.*ALERT'
            }
        },
        'POST_NEWS': {
            'file': 'logs/post_news_signal.log',
            'patterns': {
                'sinyal_üretildi': r'POST.*NEWS.*SİNYAL|HABER SONRASI.*SİNYAL',
                'işlem_açıldı': r'POST.*NEWS.*İŞLEM.*GÖNDERİLİYOR|HABER SONRASI.*İŞLEM',
                'işlem_başarısız': r'POST.*NEWS.*BAŞARISIZ|HABER SONRASI.*BAŞARISIZ',
                'cooldown': r'POST.*NEWS.*COOLDOWN|HABER SONRASI.*COOLDOWN'
            }
        },
        'PRE_NEWS': {
            'file': 'logs/pre_news_signal.log',
            'patterns': {
                'sinyal_üretildi': r'PRE.*NEWS.*SİNYAL|HABER ÖNCESİ.*SİNYAL',
                'işlem_açıldı': r'PRE.*NEWS.*İŞLEM|HABER ÖNCESİ.*İŞLEM',
                'işlem_başarısız': r'PRE.*NEWS.*BAŞARISIZ|HABER ÖNCESİ.*BAŞARISIZ',
                'stop_hunt': r'STOP.*HUNT|stop.*hunt',
                'cooldown': r'PRE.*NEWS.*COOLDOWN|HABER ÖNCESİ.*COOLDOWN'
            }
        },
        'ORDER_FLOW': {
            'file': 'logs/order_flow_signal.log',
            'patterns': {
                'sinyal_üretildi': r'ORDER.*FLOW.*SİNYAL|EMİR.*AKIŞ.*SİNYAL',
                'işlem_açıldı': r'ORDER.*FLOW.*İŞLEM|EMİR.*AKIŞ.*İŞLEM',
                'işlem_başarısız': r'ORDER.*FLOW.*BAŞARISIZ|EMİR.*AKIŞ.*BAŞARISIZ'
            }
        },
        'BINANCE': {
            'file': 'logs/binance_signal.log',
            'patterns': {
                'sinyal_üretildi': r'BINANCE.*SİNYAL',
                'işlem_açıldı': r'BINANCE.*İŞLEM.*GÖNDERİLİYOR|BINANCE.*İŞLEM.*BAŞARILI',
                'işlem_başarısız': r'BINANCE.*İŞLEM.*BAŞARISIZ'
            }
        },
        'AI_MAIN': {
            'file': 'logs/strategy_coordinator.log',
            'patterns': {
                'sinyal_üretildi': r'🎯.*için Sinyal|Sinyal: [1-9]',
                'işlem_açıldı': r'✅.*İŞLEM.*AÇILDI|İşlem başarılı',
                'işlem_başarısız': r'❌.*İŞLEM.*BAŞARISIZ|İşlem başarısız',
                'reddedildi': r'🛑.*REJECTED|REJECTED.*Güven',
                'güven_düşük': r'GÜVEN ÇOK DÜŞÜK|Güven.*<'
            }
        }
    }
    
    # Execution log analizi
    execution_patterns = {
        'toplam_işlem': r'✅.*İŞLEM.*AÇILDI|İşlem başarılı',
        'başarısız_işlem': r'❌.*İŞLEM.*BAŞARISIZ|İşlem başarısız',
        'mt5_bağlantı_sorunu': r'MT5.*bağlantı|order_check.*None|terminal.*bağlı değil',
        'pozisyon_kapatıldı': r'Pozisyon.*kapatıldı|Position.*closed'
    }
    
    # Strateji bazlı analiz
    strategy_summary = {}
    all_errors = []
    
    for strategy_name, config in strategy_logs.items():
        print(f"\n{'='*100}")
        print(f"📈 {strategy_name} STRATEJİSİ")
        print(f"{'='*100}")
        
        results, errors = analyze_log_file(config['file'], config['patterns'])
        all_errors.extend(errors[:10])  # İlk 10 hatayı al
        
        strategy_summary[strategy_name] = results
        
        if results:
            for metric, count in sorted(results.items()):
                emoji = "✅" if "başarılı" in metric or "açıldı" in metric else "⚠️" if "başarısız" in metric or "yoksayıldı" in metric else "📊"
                print(f"  {emoji} {metric.replace('_', ' ').title()}: {count}")
        else:
            print("  ⚠️ Log dosyası bulunamadı veya veri yok")
    
    # Execution log analizi
    print(f"\n{'='*100}")
    print("🔧 EXECUTION (İŞLEM YÖNETİMİ)")
    print(f"{'='*100}")
    exec_results, exec_errors = analyze_log_file('logs/execution.log', execution_patterns)
    all_errors.extend(exec_errors[:10])
    
    for metric, count in sorted(exec_results.items()):
        emoji = "✅" if "başarılı" in metric or "toplam" in metric else "❌" if "başarısız" in metric or "sorunu" in metric else "📊"
        print(f"  {emoji} {metric.replace('_', ' ').title()}: {count}")
    
    # Position states analizi
    print(f"\n{'='*100}")
    print("📦 AÇIK POZİSYONLAR")
    print(f"{'='*100}")
    
    try:
        with open('logs/position_states.json', 'r', encoding='utf-8') as f:
            positions = json.load(f)
        
        if positions:
            total_positions = 0
            for symbol, pos_data in positions.items():
                if isinstance(pos_data, dict):
                    pos_count = len([k for k, v in pos_data.items() if isinstance(v, list) and len(v) > 0])
                    if pos_count > 0:
                        print(f"  📊 {symbol}: {pos_count} açık pozisyon")
                        total_positions += pos_count
            print(f"\n  ✅ Toplam Açık Pozisyon: {total_positions}")
        else:
            print("  ℹ️ Açık pozisyon yok")
    except Exception as e:
        print(f"  ⚠️ Pozisyon durumu okunamadı: {e}")
    
    # Hata özeti
    print(f"\n{'='*100}")
    print("⚠️ KRİTİK HATALAR (Son 20)")
    print(f"{'='*100}")
    
    if all_errors:
        for i, error in enumerate(all_errors[:20], 1):
            # Sadece önemli kısımları göster
            error_short = error[:150] + "..." if len(error) > 150 else error
            print(f"  {i}. {error_short}")
    else:
        print("  ✅ Kritik hata yok")
    
    # Özet istatistikler
    print(f"\n{'='*100}")
    print("📊 ÖZET İSTATİSTİKLER")
    print(f"{'='*100}")
    
    total_signals = sum(sum(r.values()) for r in strategy_summary.values() if 'sinyal_üretildi' in r)
    total_trades = sum(sum(r.values()) for r in strategy_summary.values() if 'işlem_açıldı' in r)
    total_failed = sum(sum(r.values()) for r in strategy_summary.values() if 'işlem_başarısız' in r)
    
    print(f"  📈 Toplam Sinyal Üretildi: {total_signals}")
    print(f"  ✅ Toplam İşlem Açıldı: {total_trades}")
    print(f"  ❌ Toplam Başarısız İşlem: {total_failed}")
    
    if total_trades > 0:
        success_rate = ((total_trades - total_failed) / total_trades) * 100
        print(f"  📊 Başarı Oranı: {success_rate:.1f}%")
    
    # Strateji karşılaştırması
    print(f"\n{'='*100}")
    print("🏆 STRATEJİ KARŞILAŞTIRMASI")
    print(f"{'='*100}")
    
    strategy_comparison = []
    for strategy_name, results in strategy_summary.items():
        signals = results.get('sinyal_üretildi', 0)
        trades = results.get('işlem_açıldı', 0)
        failed = results.get('işlem_başarısız', 0)
        
        if signals > 0:
            conversion_rate = (trades / signals) * 100 if signals > 0 else 0
            success_rate = ((trades - failed) / trades * 100) if trades > 0 else 0
            
            strategy_comparison.append({
                'strategy': strategy_name,
                'signals': signals,
                'trades': trades,
                'failed': failed,
                'conversion': conversion_rate,
                'success': success_rate
            })
    
    # Sırala ve göster
    strategy_comparison.sort(key=lambda x: x['trades'], reverse=True)
    
    print(f"\n{'Strateji':<20} {'Sinyal':<10} {'İşlem':<10} {'Başarısız':<12} {'Dönüşüm %':<12} {'Başarı %':<12}")
    print("-" * 100)
    
    for comp in strategy_comparison:
        print(f"{comp['strategy']:<20} {comp['signals']:<10} {comp['trades']:<10} {comp['failed']:<12} {comp['conversion']:<11.1f}% {comp['success']:<11.1f}%")
    
    print(f"\n{'='*100}")
    print("✅ Analiz tamamlandı!")
    print(f"{'='*100}\n")

if __name__ == "__main__":
    analyze_strategy_performance()

