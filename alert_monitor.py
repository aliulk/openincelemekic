import tkinter as tk
from tkinter import scrolledtext
import time
import os
import re

# Configuration
# Try to locate the log file dynamically
CANDIDATE_PATHS = [
    os.path.join("logs", "main.log"),             # If running from root
    os.path.join("..", "logs", "main.log"),       # If running from MT5_Project
    os.path.join("d:\\", "Learrning", "logs", "main.log") # Hard fallback
]

# Find the newest log file among candidates
best_file = None
newest_time = 0

for path in CANDIDATE_PATHS:
    if os.path.exists(path):
        mtime = os.path.getmtime(path)
        if mtime > newest_time:
            newest_time = mtime
            best_file = path

LOG_FILE = best_file

# Default if not found (will try to create or wait for it)
if LOG_FILE is None:
    LOG_FILE = os.path.join("..", "logs", "main.log")

REFRESH_RATE = 1000 # ms

class AlertMonitor:
    def __init__(self, root):
        self.root = root
        self.root.title(f"MT5 AI HUD 🚨 - İzleniyor: {LOG_FILE}")
        self.root.geometry("600x400")
        self.root.configure(bg="black")
        self.root.attributes("-topmost", True) # Always on top
        
        # Title Label
        self.label = tk.Label(root, text="CANLI ALARM MONİTÖRÜ", font=("Arial", 12, "bold"), fg="white", bg="black")
        self.label.pack(pady=5)
        
        self.root.geometry("900x600")
        
        # --- Status Bar ---
        self.status_frame = tk.Frame(self.root, bg="#2e2e2e", height=30)
        self.status_frame.pack(side=tk.TOP, fill=tk.X)
        
        self.status_label = tk.Label(self.status_frame, text="Veri Sistemi: Bekleniyor...", bg="#2e2e2e", fg="#00ff00", font=("Consolas", 10))
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        # --- Main Text Area ---
        self.text_area = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, font=("Consolas", 10), bg="black", fg="white")
        self.text_area.pack(expand=True, fill='both')
        
        # Tags for coloring
        self.text_area.tag_config("WHALE", foreground="cyan", font=("Consolas", 10, "bold"))
        self.text_area.tag_config("NEWS", foreground="white", background="red", font=("Consolas", 10, "bold"))
        self.text_area.tag_config("DANGER", foreground="red", font=("Consolas", 10, "bold"))
        self.text_area.tag_config("SUCCESS", foreground="#00ff00") # Bright Green
        self.text_area.tag_config("FAIL", foreground="#ff4444") # Soft Red
        self.text_area.tag_config("INFO", foreground="white")
        
        self.last_pos = 0
        self.last_printed_content = ""
        
        # Debug Info
        self.text_area.insert(tk.END, f"--- MONİTÖR BAŞLATILDI ---\n", "INFO")
        self.text_area.insert(tk.END, f"İzlenen Log Dosyası: {LOG_FILE}\n", "INFO")
        if not os.path.exists(LOG_FILE):
             self.text_area.insert(tk.END, f"UYARI: Dosya bulunamadı (henüz). Bekleniyor...\n", "DANGER")
        self.text_area.insert(tk.END, f"-----------------------\n\n", "INFO")
        
        self.check_logs()
        
    def check_logs(self):
        if os.path.exists(LOG_FILE):
            try:
                with open(LOG_FILE, "r", encoding='utf-8', errors='ignore') as f:
                    # Move to last known position
                    f.seek(0, os.SEEK_END)
                    current_size = f.tell()
                    
                    if current_size < self.last_pos:
                        self.last_pos = 0 # File truncated/recreated
                        self.text_area.insert(tk.END, f"\n[SİSTEM] Log dosyası sıfırlandı. Yeniden başlatılıyor...\n", "INFO")
                        
                    if self.last_pos == 0:
                         # On first load or reset, read the last 20KB to show recent context
                         if current_size > 20000:
                             f.seek(current_size - 20000)
                         else:
                             f.seek(0)
                    else:
                        f.seek(self.last_pos)
                    
                    # Discard the first line if we seeked (likely partial)
                    if self.last_pos > 0:
                        f.readline()
                        
                    new_lines = f.readlines()
                    self.last_pos = f.tell()
                    
                    for line in new_lines:
                        self.process_line(line)
                        
            except Exception as e:
                print(f"Error reading log: {e}")
        
        # Schedule next check
        self.root.after(REFRESH_RATE, self.check_logs)
        
    def process_line(self, line):
        # Remove ANSI codes for text widget
        clean_line = re.sub(r'\x1b\[[0-9;]*m', '', line).strip()
        if not clean_line: return
        
        # Filter Logic - Only show interesting things
        upper = clean_line.upper()
        tags = ["INFO"]
        should_show = False
        
        # Helper for Turkish chars (Check both standard and Turkish upper cases if needed)
        # Simple approach: Check multiple variations
        
        if "DATA SYSTEM" in upper or "VERI SISTEMI" in upper or "VERİ SİSTEMİ" in upper:
            tags = ["INFO"]
            should_show = True
            # Update Status Bar
            try:
                 # Extract message (remove timestamp/level if possible, or just grep "Data System")
                 parts = clean_line.split("Data System:", 1)
                 if len(parts) > 1:
                     status_msg = f"Data System: {parts[1].strip()}"
                     self.status_label.config(text=status_msg)
            except:
                 pass

        if any(x in upper for x in ["BINANCE", "BINANCE DERİNLİK", "BINANCE İŞLEM", "BINANCE SİNYAL"]):
            tags = ["WHALE"]  # Cyan color for Binance signals
            should_show = True
        elif any(x in upper for x in ["ORDER FLOW", "ORDERFLOW", "KURUMSAL AKIŞ", "DOM", "CVD", "DERİNLİK", "DENGESİZLİK"]):
            tags = ["WHALE"]  # Cyan color for Order Flow signals
            should_show = True
        elif any(x in upper for x in ["WHALE", "BALINA", "BALİNA", "SMC", "YAPI", "STRUCTURE"]):
            tags = ["WHALE"]
            should_show = True
        elif any(x in upper for x in ["NEWS", "HABER", "SOSYAL", "SOCIAL"]):
            tags = ["NEWS"]
            should_show = True
        elif any(x in upper for x in ["DIVERGENCE", "STOP HUNT", "PANIC", "COLLAPSE", "CRITICAL", "KRİZ", "KRIZ", "HATA", "ERROR", "UYARI", "WARNING"]):
            tags = ["DANGER"]
            should_show = True
        elif any(x in upper for x in ["COOL DOWN", "SYSTEM PAUSE", "SİSTEM DURAKLATILDI"]):
            tags = ["DANGER"] # Use Red for pause too
            should_show = True
        elif "SWEEPER" in upper:
            tags = ["WHALE"] # Use Cyan for sweeper
            should_show = True
        elif any(x in upper for x in ["FEEDBACK", "BLOCKED", "GERİ BİLDİRİM", "GERI BILDIRIM", "ENGELLENDİ"]):
            tags = ["SUCCESS"] # Green for successful intervention
            should_show = True
        elif any(x in upper for x in ["STUBBORN", "İNATÇI", "INATCI"]):
            tags = ["DANGER"]
            should_show = True
        elif any(x in upper for x in ["STARTING", "STOPPED", "BAŞLATILDI", "DURDURULDU"]):
             tags = ["INFO"]
             should_show = True
        elif any(x in upper for x in ["SUCCESS", "BAŞARILI", "BASARILI", "PROFIT", "KÂR", "KAR:", "KAZANÇ"]):
            tags = ["SUCCESS"]
            should_show = True
        elif any(x in upper for x in ["FAIL", "BAŞARISIZ", "BASARISIZ", "LOSS", "ZARAR"]):
            tags = ["FAIL"]
            should_show = True
        elif any(x in upper for x in ["UYKUDA", "SLEEP", "MEVCUT", "EXISTS", "ATLANIZOR", "SKIPPING", "DÖNGÜ", "CYCLE"]):
            tags = ["INFO"]
            should_show = True
            
        # Optional: Show all Signal logs
        # Refined to avoid matching python code tracebacks (e.g. 'signal': action)
        # Turkish sensitive check: SINYAL or SİNYAL
        if ("SİNYAL" in upper or "SINYAL" in upper or "SIGNAL" in upper) and "NEUTRAL" not in upper:
             should_show = True
             
        if should_show:
            if 'content_only' not in locals(): # Fallback if exception in block above
                 content_only = clean_line

            self.last_printed_content = content_only # Update last printed content only if it's shown

            # Timestamp extraction for brevity (Assume format 2025-12-12 21:07:15,643)
            # Just take HH:MM:SS
            timestamp = clean_line[:19] if len(clean_line) > 19 else ""
            # Simple formatting for the UI
            if len(timestamp) > 11:
                display_time = f"[{timestamp[11:]}]"
            else:
                display_time = "[Time?]"
            
            msg_content = clean_line[24:] if len(clean_line) > 24 else clean_line
            
            display_text = f"{display_time} {msg_content}\n"

            self.text_area.insert(tk.END, display_text, tags)
            self.text_area.see(tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = AlertMonitor(root)
    root.mainloop()
