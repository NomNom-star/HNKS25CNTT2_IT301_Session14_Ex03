"""Gom đơn thuốc theo khách cho Nhà thuốc An Khang: tạo đơn, tra đơn của khách, thuốc mua nhiều nhất, hủy đơn."""
import re

# Mỗi dòng thuốc: mã 2-8 ký tự chữ/số ASCII, khoảng trắng, x/X, và số nguyên dương.
_ITEM_RE = re.compile(r"^([A-Za-z0-9]{2,8})\s+[xX](\d+)$", re.ASCII)


def _normalize_phone(phone_text):
    """Chuẩn hóa (bỏ khoảng trắng) và kiểm tra số điện thoại 10 chữ số bắt đầu bằng 0."""
    phone = phone_text.replace(" ", "").strip()
    if len(phone) != 10 or not phone.startswith("0") or not (phone.isascii() and phone.isdigit()):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    return phone


def make_book():
    """Có sẵn. Sổ đơn mẫu: 3 đơn của 2 khách."""
    book = {"orders": {}, "by_phone": {}, "next": 1}
    for phone, items in (("0912345678", "PARA x2, VITC x1"), ("0987654321", "AMOX x1"), ("0912345678", "VITC x3")):
        add_order(book, phone, items)
    return book


def parse_items(text):
    """List (mã thuốc, số lượng) từ chuỗi kiểu "PARA x2, VITC x1"."""
    items = []
    seen_codes = set()
    for raw_part in text.split(","):
        part = raw_part.strip()
        match = _ITEM_RE.match(part)
        if not match:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")
        code = match.group(1).upper()
        quantity = int(match.group(2))
        if not 1 <= quantity <= 10:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")
        if code in seen_codes:
            raise ValueError(f"Thuốc lặp trong đơn: {code}")
        seen_codes.add(code)
        items.append((code, quantity))
    return items


def add_order(book, phone_text, items_text):
    """Tạo đơn mới; trả mã đơn DTxxxx."""
    # Kiểm tra toàn bộ dữ liệu trước khi cấp mã để đơn lỗi không làm nhảy book["next"].
    phone = _normalize_phone(phone_text)
    items = parse_items(items_text)
    order_id = f"DT{book['next']:04d}"
    book["next"] += 1
    book["orders"][order_id] = {"phone": phone, "items": items}
    book["by_phone"].setdefault(phone, []).append(order_id)
    return order_id


def orders_of(book, phone_text):
    """List mã đơn của khách theo thứ tự tạo."""
    phone = _normalize_phone(phone_text)
    order_ids = book["by_phone"].get(phone)
    if not order_ids:
        raise ValueError(f"Khách {phone} chưa có đơn")
    return list(order_ids)


def top_medicine(book, phone_text):
    """(mã thuốc, tổng số lượng) khách mua nhiều nhất; bằng nhau thì thuốc xuất hiện trước."""
    totals = {}
    for order_id in orders_of(book, phone_text):
        for code, quantity in book["orders"][order_id]["items"]:
            totals[code] = totals.get(code, 0) + quantity
    best_code = None
    best_quantity = 0
    # dict giữ thứ tự xuất hiện đầu tiên nên chỉ cập nhật khi lớn hơn hẳn.
    for code, quantity in totals.items():
        if quantity > best_quantity:
            best_code = code
            best_quantity = quantity
    return (best_code, best_quantity)


def cancel_order(book, order_text):
    """Hủy đơn; trả số điện thoại của đơn."""
    order_id = order_text.strip().upper()
    if order_id not in book["orders"]:
        raise ValueError(f"Không có đơn {order_id}")
    phone = book["orders"].pop(order_id)["phone"]
    phone_orders = book["by_phone"][phone]
    phone_orders.remove(order_id)
    if not phone_orders:
        del book["by_phone"][phone]
    return phone
