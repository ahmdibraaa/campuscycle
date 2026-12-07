"""Konstanta aplikasi (tanpa dependensi Streamlit agar mudah diuji)."""
BUCKET = "item-images"
ALLOWED_EXT = ("jpg", "jpeg", "png", "webp")
MAX_IMAGE_MB = 2
CONDITIONS = ["Baru", "Seperti baru", "Baik", "Cukup", "Perlu perbaikan"]
LISTING_TYPES = ("SALE", "RENT", "BOTH", "LEND")
LISTING_LABEL = {"SALE": "Dijual", "RENT": "Disewakan", "BOTH": "Dijual & Disewakan", "LEND": "Dipinjamkan"}
REQUEST_LABEL = {"BUY": "Beli", "RENT": "Sewa", "BORROW": "Pinjam"}
# Filter Explore -> listing_type di DB
TYPE_FILTER = {"Semua": None, "Beli": ["SALE", "BOTH"], "Sewa": ["RENT", "BOTH"], "Pinjam": ["LEND"]}
SORTS = ["Terbaru", "Harga terendah"]
STATUS_ICON = {"PENDING": "🟡   ", "ACCEPTED": "🟢", "REJECTED": "🔴", "CANCELLED": "⚪", "COMPLETED": "✅",
               "ONGOING": "🔵", "OVERDUE": "🔴", "RETURNED": "✅"}
