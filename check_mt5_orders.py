
import MetaTrader5 as mt5
from datetime import datetime, timedelta
import pandas as pd

def check_history():
    if not mt5.initialize():
        print("MT5 init failed")
        return

    # Son 24 saat
    from_date = datetime.now() - timedelta(hours=24)
    to_date = datetime.now() + timedelta(hours=1)
    
    print(f"🔍 Checking History from {from_date} to {to_date}...")
    
    # Deals (Gerçekleşen İşlemler)
    deals = mt5.history_deals_get(from_date, to_date)
    
    if deals:
        print(f"\n✅ Bulunan İşlem (DEAL) Sayısı: {len(deals)}")
        df = pd.DataFrame(list(deals), columns=deals[0]._asdict().keys())
        # Zamanı okunur yap
        df['time'] = pd.to_datetime(df['time'], unit='s')
        
        # Sadece bizim botun Magic Number'ı (123456)
        # Config'den okumak lazım ama manuel filtreleyelim
        # print(df[['ticket', 'time', 'type', 'symbol', 'volume', 'price', 'profit', 'comment']].tail(20))
        
        for deal in deals:
            if deal.symbol == "": continue # Balance işlemleri
            type_str = "BUY" if deal.type == 0 else "SELL" if deal.type == 1 else f"TYPE_{deal.type}"
            entry_str = "ENTRY" if deal.entry == 0 else "EXIT" if deal.entry == 1 else "IN/OUT"
            
            print(f"🎫 TICKET: {deal.ticket} | {deal.time} (Unix) | {deal.symbol} | {type_str} | {entry_str} | Vol: {deal.volume} | Profit: {deal.profit} | Comment: {deal.comment}")
    else:
        print("❌ Hiç DEAL bulunamadı.")

    # Orders (Emirler - Açık veya Geçmiş)
    print("\n🔍 Checking Orders History...")
    orders = mt5.history_orders_get(from_date, to_date)
    if orders:
        print(f"✅ Bulunan Emir (ORDER) Sayısı: {len(orders)}")
        for order in orders:
             type_str = "BUY" if order.type == 0 else "SELL" if order.type == 1 else f"TYPE_{order.type}"
             state_str = "FILLED" if order.state == mt5.ORDER_STATE_FILLED else "CANCELED" if order.state == mt5.ORDER_STATE_CANCELED else f"STATE_{order.state}"
             print(f"📜 ORDER: {order.ticket} | {order.symbol} | {type_str} | Status: {state_str} | Comment: {order.comment}")
    else:
        print("❌ Hiç ORDER bulunamadı.")

    mt5.shutdown()

if __name__ == "__main__":
    check_history()
