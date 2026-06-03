import re

class TokoElektronik:
    def __init__(self):
        # Database Produk Elektronik dengan Info Tambahan
        # Key menggunakan satu kata lowercase untuk pencocokan regex
        self.menu_data = {
            "headphone": {"price": 350000, "emoji": "🎧", "desc": "Headphone nirkabel dengan noise cancelling"},
            "powerbank": {"price": 275000, "emoji": "🔋", "desc": "Powerbank 20.000 mAh fast charging 65W"},
            "flashdisk": {"price": 85000, "emoji": "💾", "desc": "Flash disk USB 3.0 64GB kecepatan tinggi"},
            "charger": {"price": 120000, "emoji": "🔌", "desc": "Charger adaptor GaN 65W multi-port"},
            "kabel": {"price": 45000, "emoji": "🧵", "desc": "Kabel data USB-C to USB-C 1 meter 100W"},
            "mouse": {"price": 195000, "emoji": "🖱️", "desc": "Mouse wireless ergonomis 2.4GHz silent click"},
            "keyboard": {"price": 320000, "emoji": "⌨️", "desc": "Keyboard mekanikal compact TKL hot-swap"},
            "speaker": {"price": 450000, "emoji": "🔊", "desc": "Speaker Bluetooth 5.3 portable tahan air IPX7"},
        }

        # Regex Patterns
        self.re_number = r"\b(\d+)\b"
        # Membuat pola regex dinamis dari keys katalog produk
        menu_keys = "|".join(self.menu_data.keys())
        self.re_menu = rf"\b({menu_keys})\b"
        self.re_split = r"[,.]|\bdan\b|\b&\b"  # Pemisah kalimat

        # Regex untuk pembatalan/pengurangan belanjaan
        self.re_cancel_all = r"\b(batalkan semua|hapus semua|reset keranjang|kosongkan)\b"
        self.re_reduce = r"\b(batalkan|kurangi|tidak jadi|hapus|cancel)\b"

    def _parse_single_segment(self, text):
        """Helper untuk memproses satu potongan kalimat (misal: '2 mouse')"""
        text = text.lower().strip()

        # 1. Cari Item Produk
        item_match = re.search(self.re_menu, text)
        if not item_match:
            return None

        item_key = item_match.group(1)

        # 2. Cari Jumlah (Default 1 unit)
        qty_match = re.search(self.re_number, text)
        qty = int(qty_match.group(1)) if qty_match else 1

        return {
            "item": item_key,
            "qty": qty,
            "price": self.menu_data[item_key]["price"],
            "emoji": self.menu_data[item_key]["emoji"],
        }

    def detect_intent(self, text):
        text = text.lower()
        if re.search(r"\b(reset|ulang|batal semua)\b", text):
            return "RESET"
        if re.search(self.re_cancel_all, text):
            return "CANCEL_ALL"
        if re.search(self.re_reduce, text):
            return "REDUCE_ITEM"
        # Kata kunci relevan toko elektronik
        if re.search(r"(menu|daftar|apa saja|jual apa|list|produk|katalog|stok|barang)", text):
            return "ASK_MENU"
        if re.search(r"\b(selesai|bayar|checkout|cukup)\b", text):
            return "CHECKOUT"
        if re.search(r"\b(ya|yes|oke|betul|siap|baik)\b", text):
            return "YES"
        if re.search(r"\b(tidak|enggak|batal|no|salah)\b", text):
            return "NO"
        return "UNKNOWN"

    def print_menu(self):
        print("--- DAFTAR PRODUK ELEKTRONIK ---")
        for key, info in self.menu_data.items():
            print(f"{info['emoji']} {key.capitalize()} - Rp{info['price']:,} : {info['desc']}")
