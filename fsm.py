import re
from enum import Enum, auto
from engine import TokoElektronik as NLPEngine


class State(Enum):
    IDLE = auto()
    ORDERING = auto()
    CONFIRMATION = auto()
    PAYMENT = auto()


class ElektronikFSM:
    def __init__(self):
        self.state = State.IDLE
        self.nlp = NLPEngine()
        self.cart = []
        self.response = ""

    def get_response(self):
        return self.response

    def calculate_total(self):
        return sum(item["price"] * item["qty"] for item in self.cart)

    def get_menu_text(self):
        teks_menu = "**🖥️ Katalog Produk Elektronik**\n"
        for key, data in self.nlp.menu_data.items():
            teks_menu += f"- {data['emoji']} **{key.capitalize()}** (Rp {data['price']:,}): *{data['desc']}*\n"
        teks_menu += "\nSilakan ketik pesanan Anda (contoh: *'Beli 2 mouse dan 1 keyboard'*)."
        return teks_menu

    def reduce_cart(self, item_to_reduce, qty_to_remove):
        found = False
        message = ""

        for item in self.cart:
            if item["item"] == item_to_reduce:
                item["qty"] -= qty_to_remove
                found = True
                if item["qty"] <= 0:
                    self.cart.remove(item)
                    message = f"❌ **{item_to_reduce.capitalize()}** telah dihapus dari keranjang."
                else:
                    message = (
                        f"📉 **{item_to_reduce.capitalize()}** dikurangi {qty_to_remove}. "
                        f"Sisa di keranjang: {item['qty']}."
                    )
                break

        if not found:
            message = f"Gagal: **{item_to_reduce.capitalize()}** tidak ditemukan di keranjang Anda."
        return message

    def step(self, user_input=""):
        user_input = user_input.strip()
        intent = self.nlp.detect_intent(user_input)

        # GLOBAL RESET
        if intent in ("RESET", "RESET_SYSTEM"):
            self.__init__()
            self.response = "Sistem di-reset. Halo! Ada produk elektronik yang bisa saya bantu carikan?"
            return

        # STATE: IDLE
        if self.state == State.IDLE:
            self.state = State.ORDERING
            self.response = (
                "Halo! Selamat datang di Toko Elektronik. 🖥️\n"
                "Mau beli produk apa hari ini? Ketik **'katalog'** atau **'produk'** untuk melihat daftar lengkap kami."
            )
            return

        # STATE: ORDERING
        elif self.state == State.ORDERING:

            if intent == "ASK_MENU":
                self.response = self.get_menu_text()

            elif intent == "CANCEL_ALL":
                self.cart = []
                self.response = "🗑️ Keranjang belanja Anda telah dikosongkan. Mau pilih produk yang lain?"

            elif intent == "REDUCE_ITEM":
                items_to_remove = self._parse_multiple_segments(user_input)
                if items_to_remove:
                    results = []
                    for itm in items_to_remove:
                        res = self.reduce_cart(itm["item"], itm["qty"])
                        results.append(res)
                    self.response = "\n".join(results)
                else:
                    self.response = "Produk apa yang ingin dikurangi? Contoh: *'batalkan 1 mouse'*."

            elif intent == "CHECKOUT":
                if not self.cart:
                    self.response = "🛒 Keranjang belanja Anda masih kosong. Silakan pilih produk terlebih dahulu."
                else:
                    self.state = State.CONFIRMATION
                    detail = "\n".join(
                        [f"- {i['emoji']} {i['item'].capitalize()} x{i['qty']}" for i in self.cart]
                    )
                    self.response = (
                        f"🛒 Isi keranjang Anda:\n{detail}\n\n"
                        f"Total: **Rp {self.calculate_total():,}**\n\n"
                        "Apakah pesanan sudah benar dan lanjut ke pembayaran? (Ya/Tidak)"
                    )

            else:
                new_orders = self._parse_multiple_segments(user_input)
                if new_orders:
                    for order in new_orders:
                        existing = next((i for i in self.cart if i["item"] == order["item"]), None)
                        if existing:
                            existing["qty"] += order["qty"]
                        else:
                            menu_info = self.nlp.menu_data[order["item"]]
                            order.update({"price": menu_info["price"], "emoji": menu_info["emoji"]})
                            self.cart.append(order)
                    self.response = (
                        "✅ Produk berhasil ditambahkan ke keranjang.\n"
                        "Ada produk lain? (Ketik **'bayar'** atau **'checkout'** jika sudah selesai)"
                    )
                else:
                    self.response = (
                        "Maaf, saya tidak mengerti produk yang Anda maksud. 🤔\n"
                        "Coba ketik: *'beli 2 mouse'* atau *'lihat katalog'*."
                    )

        # STATE: CONFIRMATION
        elif self.state == State.CONFIRMATION:
            if intent == "YES":
                self.state = State.PAYMENT
                self.step()
            elif intent == "NO":
                self.state = State.ORDERING
                self.response = "Siap, silakan lanjut memilih atau mengubah pesanan Anda."
            else:
                self.response = "Mohon konfirmasi dengan menjawab **'Ya'** atau **'Tidak'**."

        # STATE: PAYMENT
        elif self.state == State.PAYMENT:
            total = self.calculate_total()
            self.response = (
                f"✅ Pembayaran sebesar **Rp {total:,}** berhasil!\n\n"
                "🚚 Pesanan Anda sedang diproses dan akan segera dikirim. Terima kasih sudah belanja di Toko Elektronik! 🙏"
            )
            self.cart = []
            self.state = State.IDLE

    def _parse_multiple_segments(self, text):
        """
        Memecah teks input (misal: '2 mouse dan 1 keyboard')
        menjadi list pesanan menggunakan _parse_single_segment.
        """
        segments = re.split(self.nlp.re_split, text)
        orders = []
        for seg in segments:
            parsed = self.nlp._parse_single_segment(seg)
            if parsed:
                orders.append(parsed)
        return orders
