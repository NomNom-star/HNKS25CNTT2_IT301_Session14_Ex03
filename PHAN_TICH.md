# Phân tích và thiết kế: đơn thuốc An Khang

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Tạo đơn** (`add_order`) | `phone_text` (`str`): SĐT 10 chữ số, bắt đầu bằng `0` (bỏ khoảng trắng).<br>`items_text` (`str`): các dòng thuốc phân cách bởi `,`, dạng `MÃ xSỐ` (mã 2–8 ký tự chữ/số không phân biệt hoa/thường, số lượng 1–10). | Tạo mã đơn `DTxxxx` tăng dần và trả về mã đơn.<br>CLI in: `Đã tạo đơn <MÃ>.` | - SĐT sai (rỗng, khác 10 chữ số, có ký tự không phải số, không bắt đầu bằng `0`): `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`<br>- **Bẫy 1** (thuốc lặp, kể cả khác hoa/thường như `PARA x1, VITC x2, para x3`): `Lỗi: Thuốc lặp trong đơn: <MÃ>`<br>- **Bẫy 2** (thiếu `x`, thiếu số lượng, số lượng `< 1` hoặc `> 10`, mã `< 2` hoặc `> 8` ký tự, ký tự lạ như `-`, dòng rỗng giữa hai dấu phẩy hoặc chuỗi rỗng): `Lỗi: Dòng thuốc sai dạng: <phần sai>`<br>- **Bẫy 3** (đơn lỗi): không cấp mã đơn, `book["next"]` giữ nguyên; đơn hợp lệ sau lấy số liền kề. |
| **2.1 Tra cứu — Danh sách đơn** (`orders_of`) | `phone_text` (`str`), chọn menu phụ `'1'` (`str`). | Danh sách mã đơn của khách theo thứ tự tạo.<br>CLI in: `Các đơn: <DTxxxx, ...>` | - **Bẫy 4** (khách chưa từng mua hoặc đã hủy hết đơn): `Lỗi: Khách <số> chưa có đơn`<br>- SĐT sai định dạng: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`<br>- **Bẫy 5**: chỉ tra khóa trên `book["by_phone"]`, không duyệt toàn bộ đơn. |
| **2.2 Tra cứu — Thuốc mua nhiều nhất** (`top_medicine`) | `phone_text` (`str`), chọn menu phụ `'2'` (`str`). | Bộ `(mã thuốc, tổng số lượng)` cộng dồn qua mọi đơn của khách (bằng nhau lấy thuốc xuất hiện trước).<br>CLI in: `Mua nhiều nhất: <MÃ> (<SỐ>)` | - Chọn menu phụ khác `'1'`, `'2'`: `Lựa chọn không hợp lệ.`<br>- Khách chưa có đơn hoặc đã hủy hết đơn (**Bẫy 4**): `Lỗi: Khách <số> chưa có đơn`<br>- SĐT sai định dạng: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0` |
| **3. Hủy đơn** (`cancel_order`) | `order_text` (`str`): mã đơn (bỏ khoảng trắng hai đầu, không phân biệt hoa/thường). | Xóa đơn khỏi `orders` và gỡ mã đơn khỏi `by_phone[phone]` (xóa khóa `phone` nếu rỗng); trả về SĐT của đơn.<br>CLI in: `Đã hủy đơn của khách <số>.` | - **Bẫy 4** (mã đơn không tồn tại hoặc đã hủy trước đó): `Lỗi: Không có đơn <MÃ>` |
| **4. Thoát & chọn menu** (`main`) | `choice` (`str`): `'1'`–`'4'`. | Chọn `'4'` in: `Đang lưu <số đơn hiện có> đơn. Tạm biệt!` và thoát vòng lặp. | - Nhập ngoài `'1'`–`'4'`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` và quay lại menu (chương trình không dừng vì lỗi). |

## 2. Luồng chương trình

### a) Các hàm nghiệp vụ trong `don_thuoc.py` (không gọi `input()`, `print()`)

```text
HÀM _normalize_phone(phone_text):
    phone <- bỏ khoảng trắng trong phone_text
    NẾU độ dài != 10 HOẶC không bắt đầu bằng '0' HOẶC không phải toàn chữ số ASCII:
        NÉM ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    TRẢ VỀ phone

HÀM parse_items(text):
    items <- [], seen_codes <- set()
    VỚI MỖI raw_part TRONG text.split(","):
        part <- raw_part.strip()
        NẾU part không khớp mẫu ^([A-Za-z0-9]{2,8})\s+[xX](\d+)$:
            NÉM ValueError("Dòng thuốc sai dạng: " + part)
        code <- mã viết hoa; quantity <- int(số lượng)
        NẾU quantity < 1 HOẶC quantity > 10:
            NÉM ValueError("Dòng thuốc sai dạng: " + part)
        NẾU code TRONG seen_codes:
            NÉM ValueError("Thuốc lặp trong đơn: " + code)
        THÊM code vào seen_codes; THÊM (code, quantity) vào items
    TRẢ VỀ items

HÀM add_order(book, phone_text, items_text):
    phone <- _normalize_phone(phone_text)
    items <- parse_items(items_text)
    order_id <- f"DT{book['next']:04d}"   # Chỉ cấp mã sau khi mọi kiểm tra đều đạt
    book["next"] += 1
    book["orders"][order_id] <- {"phone": phone, "items": items}
    book["by_phone"].setdefault(phone, []).append(order_id)
    TRẢ VỀ order_id

HÀM orders_of(book, phone_text):
    phone <- _normalize_phone(phone_text)
    order_ids <- book["by_phone"].get(phone)
    NẾU order_ids rỗng hoặc None:
        NÉM ValueError(f"Khách {phone} chưa có đơn")
    TRẢ VỀ bản sao list(order_ids)

HÀM top_medicine(book, phone_text):
    totals <- {}
    VỚI MỖI order_id TRONG orders_of(book, phone_text):
        VỚI MỖI (code, quantity) TRONG book["orders"][order_id]["items"]:
            totals[code] <- totals.get(code, 0) + quantity
    Chọn phần tử có tổng lớn nhất trong totals (chỉ cập nhật khi > để giữ thuốc xuất hiện trước)
    TRẢ VỀ (best_code, best_quantity)

HÀM cancel_order(book, order_text):
    order_id <- order_text.strip().upper()
    NẾU order_id KHÔNG CÓ TRONG book["orders"]:
        NÉM ValueError(f"Không có đơn {order_id}")
    phone <- book["orders"].pop(order_id)["phone"]
    Gỡ order_id khỏi book["by_phone"][phone]; nếu list rỗng thì xóa khóa phone khỏi by_phone
    TRẢ VỀ phone
```

### b) Vòng lặp CLI trong `main.py`

1. Khởi tạo `book = make_book()` (có sẵn 3 đơn `DT0001`–`DT0003`, `next = 4`).
2. Lặp vô hạn:
   - Gọi `show_menu()`.
   - Đọc `choice = input("Chọn chức năng (1-4): ").strip()`.
   - Trong khối `try ... except ValueError as error`:
     - `'1'`: nhập SĐT, nhập thuốc, gọi `add_order`, in `Đã tạo đơn <MÃ>.`.
     - `'2'`: nhập SĐT, in menu phụ `1. Danh sách đơn  2. Thuốc mua nhiều nhất`, đọc lựa chọn phụ:
       - `'1'`: gọi `orders_of`, in `Các đơn: ...`.
       - `'2'`: gọi `top_medicine`, in `Mua nhiều nhất: <MÃ> (<SỐ>)`.
       - Khác: in `Lựa chọn không hợp lệ.`.
     - `'3'`: nhập mã đơn, gọi `cancel_order`, in `Đã hủy đơn của khách <số>.`.
     - `'4'`: in `Đang lưu <len(book["orders"])> đơn. Tạm biệt!` và thoát vòng lặp.
     - Khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`.
   - Nếu bắt được `ValueError`: in `Lỗi: <thông báo>` rồi quay lại bước 2 (không dừng chương trình).

## 3. Hai dict sau từng thao tác

Trạng thái `orders` và `by_phone` (kèm `next`) qua các thao tác trên **màn hình mẫu** (và minh họa thêm 1 lượt tạo/hủy sau đó):

| Thao tác | `orders` | `by_phone` |
|---|---|---|
| **Khởi tạo `make_book()`** (`next = 4`) | `'DT0001': {'phone': '0912345678', 'items': [('PARA', 2), ('VITC', 1)]}`<br>`'DT0002': {'phone': '0987654321', 'items': [('AMOX', 1)]}`<br>`'DT0003': {'phone': '0912345678', 'items': [('VITC', 3)]}` | `'0912345678': ['DT0001', 'DT0003']`<br>`'0987654321': ['DT0002']` |
| **Lượt 1 (màn hình mẫu):** Chọn `2`, SĐT `0912345678`, chọn `1` -> `Các đơn: DT0001, DT0003` | *(không đổi)*<br>`DT0001`, `DT0002`, `DT0003` | *(không đổi — chỉ đọc `by_phone['0912345678']`)*<br>`'0912345678': ['DT0001', 'DT0003']`<br>`'0987654321': ['DT0002']` |
| **Lượt 2 (màn hình mẫu):** Chọn `2`, SĐT `0912345678`, chọn `2` -> `Mua nhiều nhất: VITC (4)` | *(không đổi — cộng từ `DT0001`, `DT0003`: `PARA=2, VITC=4`)* | *(không đổi)*<br>`'0912345678': ['DT0001', 'DT0003']`<br>`'0987654321': ['DT0002']` |
| **Lượt 3 (màn hình mẫu):** Chọn `1`, SĐT `0987654321`, thuốc `PARA x1, VITC x2, para x3` -> `Lỗi: Thuốc lặp trong đơn: PARA` | *(không đổi, `next` vẫn = `4`)* | *(không đổi)*<br>`'0912345678': ['DT0001', 'DT0003']`<br>`'0987654321': ['DT0002']` |
| **Lượt 4 (màn hình mẫu):** Chọn `1`, SĐT `0987654321`, thuốc `AMOX 2` -> `Lỗi: Dòng thuốc sai dạng: AMOX 2` | *(không đổi, `next` vẫn = `4`)* | *(không đổi)*<br>`'0912345678': ['DT0001', 'DT0003']`<br>`'0987654321': ['DT0002']` |
| **Minh họa tạo đơn hợp lệ:** Chọn `1`, SĐT `0987 654 321`, thuốc `AMOX x2` -> `Đã tạo đơn DT0004.` (`next = 5`) | Thêm `'DT0004': {'phone': '0987654321', 'items': [('AMOX', 2)]}` cùng `DT0001`, `DT0002`, `DT0003` | `'0912345678': ['DT0001', 'DT0003']`<br>`'0987654321': ['DT0002', 'DT0004']` |
| **Minh họa hủy đơn:** Chọn `3`, mã `dt0001` -> `Đã hủy đơn của khách 0912345678.` (`next = 5`) | Xóa `'DT0001'`; còn `DT0002`, `DT0003`, `DT0004` | `'0912345678': ['DT0003']`<br>`'0987654321': ['DT0002', 'DT0004']` |

## 4. Thời điểm tạo mã đơn; Big-O tra theo khách

- **Vì sao tạo mã đơn sau khi đã kiểm tra xong dữ liệu:**
  - Nếu cấp mã `DTxxxx` và tăng `book["next"]` trước khi gọi `_normalize_phone` và `parse_items`, bất kỳ đơn nào bị lỗi (sai SĐT, sai định dạng dòng thuốc, thuốc bị lặp) đều làm `book["next"]` bị tăng oan, gây nhảy cóc mã đơn (vi phạm Bẫy 3).
  - Kiểm tra toàn bộ dữ liệu trước giúp thao tác `add_order` có tính nguyên tử (atomic): dữ liệu hợp lệ hoàn toàn mới cấp mã, tăng `book["next"]` và ghi vào cả `orders` lẫn `by_phone`; nếu lỗi thì ném `ValueError` và giữ nguyên toàn bộ trạng thái sổ đơn.

- **Big-O của tra đơn theo khách so với duyệt list toàn bộ đơn:**
  - Ký hiệu $N$ là tổng số đơn của toàn chuỗi nhà thuốc, $k$ là số đơn của riêng khách hàng đang tra ($k \le N$), và $Q$ là số lần tra cứu.
  - **Bản cũ (duyệt `list` toàn bộ đơn):** Mỗi lần tra phải duyệt tuần tự qua toàn bộ $N$ đơn để lọc các đơn có cùng SĐT $\Rightarrow$ độ phức tạp thời gian $O(N)$ cho 1 lần tra, và $O(Q \cdot N)$ cho $Q$ lần tra. Với $N = 30.000$ và $Q = 3.000$, cần khoảng $9 \times 10^7$ lần kiểm tra.
  - **Bản mới (`dict` `by_phone` ánh xạ `phone -> list` mã đơn):** Tra cứu khóa SĐT trên bảng băm `dict` mất trung bình $O(1)$, sau đó sao chép danh sách $k$ mã đơn của khách mất $O(k)$ $\Rightarrow$ tổng độ phức tạp là $O(1 + k)$ (hay $O(k)$), hoàn toàn không phụ thuộc tổng số đơn $N$ của các khách khác. Với $N = 30.000$ đơn của $3.000$ khách ($k = 10$ đơn/khách) và $Q = 3.000$ lần tra, chỉ thực hiện khoảng $O(Q \cdot k) \approx 30.000$ bước, chạy dưới 3 giây dễ dàng (đạt Bẫy 5).
  - **Phát hiện thuốc lặp bằng `set`:** Khi phân tích một đơn gồm $m$ dòng thuốc, kiểm tra trùng lặp bằng `code in seen_codes` trên `set` mất trung bình $O(1)$ mỗi dòng $\Rightarrow$ tổng thời gian phân tích đơn là $O(m)$ thay vì $O(m^2)$.
