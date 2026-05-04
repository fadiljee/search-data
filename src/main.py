import os
import time
import pandas as pd
from telethon import TelegramClient
from config import API_ID, API_HASH, TARGET_GROUP
from extractor import parse_telegram_message

client = TelegramClient('sessions/fadil_session', API_ID, API_HASH)

async def search_in_tele(queries):
    """Fungsi pembantu untuk mencoba beberapa keyword pencarian"""
    for q in queries:
        if not q or pd.isna(q) or str(q).lower() == 'nan':
            continue
            
        print(f"    [*] Mencoba keyword: {q}...")
        async for message in client.iter_messages(TARGET_GROUP, search=str(q), limit=3):
            if message.text:
                return message.text, message.date
    return None, None

async def auto_scan_and_update():
    file_path = 'data/contoh.xlsx'
    
    if not os.path.exists(file_path):
        print(f"[!] File {file_path} tidak ditemukan!")
        return

    df = pd.read_excel(file_path)
    
    # Filter baris yang NAMA TEKNISI nya masih kosong/strip
    mask_empty = df['NAMA TEKNISI'].isna() | (df['NAMA TEKNISI'] == '-') | (df['NAMA TEKNISI'] == '')
    df_empty = df[mask_empty]

    if df_empty.empty:
        print("[V] Semua data sudah terisi.")
        return

    print(f"[*] Menemukan {len(df_empty)} baris kosong. Memulai pencarian berlapis...")

    for index, row in df_empty.iterrows():
        # List keyword yang akan dicoba berurutan
        search_keywords = [
            row.get('NO INTERNET'),
            row.get('NO WO BARU'),
            row.get('ORDERID')
        ]
        
        print(f"\n[>] Memproses baris {index + 1}...")
        
        raw_text, msg_date = await search_in_tele(search_keywords)
        
        if raw_text:
            found_data = parse_telegram_message(raw_text)
            print(f"    [+] DATA KETEMU! (Tanggal: {msg_date})")
            print(f"        Teknisi: {found_data['teknisi']} | Valins: {found_data['valins']}")
            
            # Update baris di dataframe
            df.at[index, 'NAMA TEKNISI'] = found_data['teknisi']
            df.at[index, 'BARCODE PORT'] = found_data['barcode']
            df.at[index, 'PORT'] = found_data['port']
            df.at[index, 'VALINS'] = found_data['valins']
            
            # Simpan setiap kali berhasil agar aman
            df.to_excel(file_path, index=False)
        else:
            print(f"    [-] Data tetap tidak ditemukan setelah mencoba semua ID.")
        
        # Jeda antar baris agar tidak kena limit Telegram
        time.sleep(1.5)

async def main():
    async with client:
        await auto_scan_and_update()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())