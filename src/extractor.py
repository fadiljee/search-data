import re

def parse_telegram_message(text):
    """
    Mengambil data detail dengan akurasi lebih tinggi pada Nama Teknisi.
    """
    data = {
        "teknisi": "-",
        "port": "-",
        "barcode": "-",
        "valins": "-"
    }
    
    if not text:
        return data

    # 1. Ambil Nama Teknisi (Mencari HANYA setelah label 'Teknisi :')
    # Menggunakan r"\bTeknisi\s*:\s*([^\n\r]+)" agar tidak tertukar dengan label 'nama :'
    teknisi_match = re.search(r"Teknisi\s*:\s*([^\n\r]+)", text, re.IGNORECASE)
    if teknisi_match:
        # Kita bersihkan hasilnya agar tidak mengambil spasi berlebih
        data["teknisi"] = teknisi_match.group(1).strip()

    # 2. Ambil Port ODP Terpakai
    port_match = re.search(r"PORT\s*ODP\s*TERPAKAI\s*:\s*(\d+)", text, re.IGNORECASE)
    if port_match:
        data["port"] = port_match.group(1).strip()

    # 3. Ambil Barcode
    barcode_match = re.search(r"BARCODE\s*:\s*(\w+)", text, re.IGNORECASE)
    if barcode_match:
        data["barcode"] = barcode_match.group(1).strip()

    # 4. Ambil Valins ID
    valins_match = re.search(r"Valins\s*ID\s*:\s*(\d+)", text, re.IGNORECASE)
    if valins_match:
        data["valins"] = valins_match.group(1).strip()

    return data