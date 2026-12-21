"""Chương trình menu dòng lệnh đơn thuốc An Khang. Chạy: python main.py"""
from don_thuoc import make_book, add_order, orders_of, top_medicine, cancel_order


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== AN KHANG - ĐƠN THUỐC =====")
    print("1. Tạo đơn")
    print("2. Tra cứu theo khách")
    print("3. Hủy đơn")
    print("4. Thoát")


def _handle_lookup(book):
    """Xử lý menu phụ tra cứu đơn theo số điện thoại khách."""
    phone_text = input("Số điện thoại: ")
    print("1. Danh sách đơn  2. Thuốc mua nhiều nhất")
    sub_choice = input("Chọn: ").strip()
    if sub_choice == "1":
        order_ids = orders_of(book, phone_text)
        print(f"Các đơn: {', '.join(order_ids)}")
    elif sub_choice == "2":
        code, quantity = top_medicine(book, phone_text)
        print(f"Mua nhiều nhất: {code} ({quantity})")
    else:
        print("Lựa chọn không hợp lệ.")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-4; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    book = make_book()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-4): ").strip()
            if choice == "1":
                phone_text = input("Số điện thoại: ")
                items_text = input("Thuốc: ")
                order_id = add_order(book, phone_text, items_text)
                print(f"Đã tạo đơn {order_id}.")
            elif choice == "2":
                _handle_lookup(book)
            elif choice == "3":
                order_text = input("Mã đơn: ")
                phone = cancel_order(book, order_text)
                print(f"Đã hủy đơn của khách {phone}.")
            elif choice == "4":
                print(f"Đang lưu {len(book['orders'])} đơn. Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except EOFError:
            break


if __name__ == "__main__":
    main()
