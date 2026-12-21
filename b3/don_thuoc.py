"""Gom đơn thuốc theo khách cho Nhà thuốc An Khang: tạo đơn, tra đơn của khách, thuốc mua nhiều nhất, hủy đơn."""
import re


def make_book():
    """Có sẵn. Sổ đơn mẫu: 3 đơn của 2 khách."""
    book = {"orders": {}, "by_phone": {}, "next": 1}
    for phone, items in (("0912345678", "PARA x2, VITC x1"), ("0987654321", "AMOX x1"), ("0912345678", "VITC x3")):
        add_order(book, phone, items)
    return book


def _clean_phone(phone_text):
    # Bỏ khoảng trắng rồi kiểm tra đúng 10 chữ số ASCII bắt đầu bằng 0
    phone = phone_text.replace(" ", "")
    if not (len(phone) == 10 and phone.startswith("0") and phone.isascii() and phone.isdigit()):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    return phone


def parse_items(text):
    """List (mã thuốc, số lượng) từ chuỗi kiểu "PARA x2, VITC x1"."""
    if not text or not text.strip():
        raise ValueError(f"Dòng thuốc sai dạng: {text.strip()}")

    items = []
    seen = set()  # phát hiện thuốc lặp trong đơn trong O(1)
    for raw in text.split(","):
        part = raw.strip()
        if not part:
            raise ValueError("Dòng thuốc sai dạng: ")
        # Khớp "MÃ xSỐ_LƯỢNG" (mã 2-8 ký tự chữ/số, không phân biệt hoa thường)
        match = re.fullmatch(r"([A-Za-z0-9]{2,8})\s+[xX](\d+)", part)
        if not match:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        code = match.group(1).upper()
        qty = int(match.group(2))
        if not (1 <= qty <= 10):
            raise ValueError(f"Dòng thuốc sai dạng: {part}")
        if code in seen:
            raise ValueError(f"Thuốc lặp trong đơn: {code}")

        seen.add(code)
        items.append((code, qty))
    return items


def add_order(book, phone_text, items_text):
    """Tạo đơn mới; trả mã đơn DTxxxx."""
    # Kiểm tra xong dữ liệu mới cấp mã để đơn lỗi không làm nhảy book["next"]
    phone = _clean_phone(phone_text)
    items = parse_items(items_text)

    order_id = f"DT{book['next']:04d}"
    book["next"] += 1
    book["orders"][order_id] = {"phone": phone, "items": items}
    book["by_phone"].setdefault(phone, []).append(order_id)
    return order_id


def orders_of(book, phone_text):
    """List mã đơn của khách theo thứ tự tạo."""
    phone = _clean_phone(phone_text)
    order_ids = book["by_phone"].get(phone)  # tra dict theo số ĐT: trung bình O(1)
    if not order_ids:
        raise ValueError(f"Khách {phone} chưa có đơn")
    return list(order_ids)


def top_medicine(book, phone_text):
    """(mã thuốc, tổng số lượng) khách mua nhiều nhất; bằng nhau thì thuốc xuất hiện trước."""
    order_ids = orders_of(book, phone_text)
    totals = {}
    for oid in order_ids:
        for code, qty in book["orders"][oid]["items"]:
            totals[code] = totals.get(code, 0) + qty

    best_code = None
    best_qty = -1
    # Dùng > để giữ thuốc xuất hiện trước khi tổng số lượng bằng nhau
    for code, qty in totals.items():
        if qty > best_qty:
            best_qty = qty
            best_code = code
    return best_code, best_qty


def cancel_order(book, order_text):
    """Hủy đơn; trả số điện thoại của đơn."""
    order_id = order_text.strip().upper()
    order = book["orders"].pop(order_id, None)
    if order is None:
        raise ValueError(f"Không có đơn {order_id}")

    phone = order["phone"]
    customer_orders = book["by_phone"][phone]
    customer_orders.remove(order_id)
    if not customer_orders:
        del book["by_phone"][phone]  # xóa khóa rỗng để tra cứu báo chưa có đơn
    return phone