# Phân tích và thiết kế: đơn thuốc An Khang

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tạo đơn (`add_order`) | `phone_text: str`, `items_text: str` | `Đã tạo đơn DTxxxx` (mã tăng dần, lưu vào `orders` và `by_phone`) | SĐT sai: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`; dòng thuốc sai (thiếu `x`, số lượng 0 hoặc 11, mã quá ngắn/dài, ký tự lạ, dòng rỗng): `Lỗi: Dòng thuốc sai dạng: <phần sai>`; thuốc lặp khác kiểu hoa/thường (`PARA x1, VITC x2, para x3`): `Lỗi: Thuốc lặp trong đơn: <MÃ>`; đơn lỗi không làm tăng mã `next` |
| 2.1. Tra cứu - Danh sách đơn (`orders_of`) | `phone_text: str`, lựa chọn phụ `"1"` | `Các đơn: DT0001, DT0003` (theo đúng thứ tự tạo) | SĐT sai: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`; khách chưa có đơn hoặc đã hủy hết đơn: `Lỗi: Khách <số> chưa có đơn` |
| 2.2. Tra cứu - Thuốc mua nhiều nhất (`top_medicine`) | `phone_text: str`, lựa chọn phụ `"2"` | `Mua nhiều nhất: <MÃ> (<tổng>)` (bằng nhau lấy thuốc xuất hiện trước) | SĐT sai: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`; khách chưa có đơn hoặc đã hủy hết đơn: `Lỗi: Khách <số> chưa có đơn` |
| 3. Hủy đơn (`cancel_order`) | `order_text: str` | `Đã hủy đơn của <số>` (xóa khỏi `orders` và `by_phone`, nếu khách hết đơn thì xóa luôn khóa SĐT) | Đơn không tồn tại hoặc hủy lại đơn đã hủy: `Lỗi: Không có đơn <MÃ>` |
| 4. Thoát | Lựa chọn `"4"` | In lời chào kèm tổng số đơn hiện có và thoát vòng lặp | Nhập menu ngoài `1-4` (hoặc menu phụ ngoài `1-2`): in thông báo lỗi lựa chọn và quay lại menu chính |

## 2. Luồng chương trình

1. Khởi tạo sổ đơn mẫu `book = make_book()` gồm hai `dict` (`orders`, `by_phone`) và bộ đếm `next = 4`.
2. Lặp vô hạn:
   - In menu chính gồm 4 chức năng (`1` Tạo đơn, `2` Tra cứu theo khách, `3` Hủy đơn, `4` Thoát).
   - Đọc lựa chọn `choice` từ người dùng.
   - Bọc phần xử lý trong khối `try ... except ValueError`:
     - Chọn `1`: nhập SĐT và chuỗi thuốc → gọi `add_order` (chuẩn hóa SĐT → gọi `parse_items` dùng `set` kiểm tra định dạng và trùng thuốc → hợp lệ hết mới cấp mã `DTxxxx`, tăng `next`, ghi vào `orders` và `by_phone.setdefault(phone, []).append(order_id)`).
     - Chọn `2`: nhập SĐT và chọn menu phụ → `1` gọi `orders_of`, `2` gọi `top_medicine` (tra trực tiếp `by_phone[phone]` rồi cộng dồn số lượng bằng `dict` `totals`, chọn `max` bằng điều kiện `>`).
     - Chọn `3`: nhập mã đơn → gọi `cancel_order` (chuẩn hóa mã → `orders.pop()` → gỡ mã khỏi `by_phone[phone]`, nếu list rỗng thì xóa khóa `phone`).
     - Chọn `4`: in tổng số đơn hiện có rồi `break`.
     - Lựa chọn sai: in lỗi lựa chọn không hợp lệ.
   - Nếu gặp `ValueError`: in `Lỗi: <thông báo>` rồi quay lại menu chính, không làm dừng chương trình.

## 3. Hai dict sau từng thao tác

| Thao tác | orders | by_phone |
|---|---|---|
| Sau `make_book()` (ban đầu) | `{"DT0001": {"phone": "0912345678", "items": [("PARA", 2), ("VITC", 1)]}, "DT0002": {"phone": "0987654321", "items": [("AMOX", 1)]}, "DT0003": {"phone": "0912345678", "items": [("VITC", 3)]}}` | `{"0912345678": ["DT0001", "DT0003"], "0987654321": ["DT0002"]}` |
| `2` → `0912345678` → `1` (in `Các đơn: DT0001, DT0003`) | Không đổi | Không đổi |
| `2` → `0912345678` → `2` (in `Mua nhiều nhất: VITC (4)`) | Không đổi | Không đổi |
| `1` → `0987654321`, `PARA x1, VITC x2, para x3` (báo `Lỗi: Thuốc lặp trong đơn: PARA`) | Không đổi (`next` vẫn là `4`) | Không đổi |
| `1` → `0987654321`, `AMOX 2` (báo `Lỗi: Dòng thuốc sai dạng: AMOX 2`) | Không đổi (`next` vẫn là `4`) | Không đổi |

## 4. Thời điểm tạo mã đơn; Big-O tra theo khách

- **Vì sao tạo mã đơn sau khi kiểm tra xong dữ liệu:** Nếu tăng `book["next"]` hoặc cấp mã `DTxxxx` trước khi kiểm tra SĐT và chuỗi thuốc, các đơn bị từ chối (trùng thuốc, sai dạng) sẽ làm nhảy số, tạo lỗ hổng mã đơn. Chỉ tăng `book["next"]` khi toàn bộ kiểm tra đã qua đảm bảo mã đơn luôn liên tục.
- **Big-O tra đơn theo khách:**
  - Dùng `dict` `by_phone`: trung bình **O(1)** để lấy danh sách mã đơn của một khách (trả về bản sao list dài `m` đơn của riêng khách đó tốn O(m)). Với `30.000` đơn của `3.000` khách và `3.000` lần tra, số lần tra khóa chỉ khoảng `3.000` phép toán băm.
  - Nếu duyệt `list` toàn bộ đơn: mỗi lần tra phải duyệt qua tất cả `n` đơn tốn **O(n)**. Với `30.000` đơn và `3.000` lần tra sẽ tốn khoảng `30.000 × 3.000 = 90.000.000` phép so sánh, chậm hơn rất nhiều.