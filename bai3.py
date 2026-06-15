# 1. Tỷ giá (point_value_vnd) làm Class Attribute
# Bản chất: Tỷ giá quy đổi điểm là chính sách áp dụng chung cho toàn bộ chuỗi cửa hàng, mọi khách hàng đều dùng chung một tỷ giá giống nhau.
# Tại sao không dùng self? Nếu khai báo trong __init__ (Instance Attribute), mỗi thẻ thành viên tạo ra sẽ giữ một bản sao tỷ giá riêng. Khi cần cập nhật tỷ giá mới ở Chức năng 5, hệ thống sẽ phải dùng vòng lặp để sửa từng đối tượng một. Việc này gây lãng phí bộ nhớ, giảm hiệu năng và dễ dẫn đến lỗi bất đồng bộ dữ liệu (thẻ cũ chưa cập nhật, thẻ mới đã ăn theo tỷ giá mới). Để ở cấp Class giúp cập nhật một nơi, áp dụng ngay lập tức cho toàn hệ thống.
# 2. Hàm check mã thẻ (is_valid_card_id) làm @staticmethod
# Bản chất: Đây là một hàm tiện ích (Utility Function), chỉ làm nhiệm vụ kiểm tra logic của một chuỗi ký tự đầu vào (có bắt đầu bằng "RC" và đi kèm 2 chữ số hay không). Logic này hoàn toàn độc lập, không cần truy cập hay thay đổi dữ liệu của đối tượng (self) hay của lớp (cls).
# Tại sao không cần tạo Object? Cơ chế này giúp chặn lỗi ngay từ "vòng gửi xe". Nếu mã thẻ nhập vào không hợp lệ (ví dụ: viết thường rc01 hoặc quá dài RC100), hệ thống sẽ từ chối ngay lập tức mà không cần tốn tài nguyên bộ nhớ để khởi tạo một Object lỗi.
# 3. Bảo mật bằng Đóng gói (Encapsulation) qua Name Mangling (__points)
# Bản chất: Sử dụng tiền tố hai dấu gạch dưới (__points và __tier) để kích hoạt cơ chế Name Mangling của Python, che giấu các thuộc tính này khỏi sự can thiệp trực tiếp từ bên ngoài Class
# Giải quyết bài toán gì? Triệt tiêu hoàn toàn nguy cơ gian lận điểm số hoặc lỗi ghi đè dữ liệu bừa bãi. Nhân viên hoặc các hàm bên ngoài không thể can thiệp bằng các lệnh gán trực tiếp như card.points = 99999. Điểm số của khách hàng bắt buộc phải đi qua hai "cổng kiểm soát" có logic nghiêm ngặt: phải có hóa đơn hợp lệ mới được cộng điểm (earn_points) và phải có đủ điểm tồn kho mới được trừ điểm (redeem_points).

import re

class MemberCard:
    # Class Attribute: Tỷ giá chung toàn hệ thống
    point_value_vnd = 1000

    def __init__(self, card_id: str, name: str):
        self.card_id = card_id
        self.name = name.title()  # Chuẩn hóa định dạng tên (Ví dụ: le van cuong -> Le Van Cuong)
        self.__points = 0         # Private Attribute
        self.__tier = "Standard"  # Private Attribute

    # --- GETTERS (@property) ---
    @property
    def points(self):
        return self.__points

    @property
    def tier(self):
        return self.__tier

    # --- STATIC METHOD ---
    @staticmethod
    def is_valid_card_id(card_id: str) -> bool:
        """Kiểm tra định dạng thẻ: bắt đầu bằng 'RC' và đúng 2 chữ số tiếp theo"""
        return bool(re.match(r"^RC\d{2}$", card_id))

    # --- CLASS METHOD ---
    @classmethod
    def update_point_value(cls, new_value: int):
        cls.point_value_vnd = new_value

    # --- INSTANCE METHODS ---
    def earn_points(self, bill_amount: int) -> int:
        """Tích điểm từ hóa đơn (10,000 VNĐ = 1 điểm) và tự động thăng hạng"""
        points_earned = bill_amount // 10000
        self.__points += points_earned
        
        # Tự động thăng hạng VIP nếu đạt từ 100 điểm trở lên
        if self.__points >= 100:
            self.__tier = "VIP"
            
        return points_earned

    def redeem_points(self, points_to_use: int) -> tuple[bool, int]:
        """Tiêu điểm đổi ưu đãi giảm giá"""
        if points_to_use <= 0 or points_to_use > self.__points:
            return False, 0
        
        self.__points -= points_to_use
        discount_amount = points_to_use * MemberCard.point_value_vnd
        return True, discount_amount


# ======================================================
# LUỒNG CHẠY CHƯƠNG TRÌNH CHÍNH (MAIN FLOW)
# ======================================================
def find_card(card_id: str, database: list[MemberCard]) -> MemberCard | None:
    """Hàm bổ trợ tìm kiếm thẻ trong database"""
    for card in database:
        if card.card_id == card_id:
            return card
    return None

def main():
    # Khởi tạo database và nạp sẵn 2 tài khoản mẫu như đề bài
    cards_database = [
        MemberCard("RC01", "Nguyen Van A"),
        MemberCard("RC02", "Tran Thi B")
    ]
    cards_database[0].earn_points(1500000) # RC01 tích 150 điểm -> VIP
    cards_database[1].earn_points(200000)  # RC02 tích 20 điểm -> Standard

    while True:
        print("\n===== HỆ THỐNG THÈ THÀNH VIÊN RIKKEI COFFEE =====")
        print("1. Xem danh sách thẻ thành viên")
        print("2. Đăng ký thẻ mới")
        print("3. Khách mua hàng (Tích điểm)")
        print("4. Khách dùng điểm (Đổi ưu đãi)")
        print("5. Cập nhật tỷ giá quy đổi điểm (Hệ thống)")
        print("6. Thoát chương trình")
        print("======================================================")
        
        choice = input("Chọn chức năng (1-6): ").strip()
        
        if choice == "1":
            print("\n--- DANH SÁCH THÈ THÀNH VIÊN ---")
            if not cards_database:
                print("Hệ thống hiện chưa có thẻ thành viên nào.")
            else:
                for idx, card in enumerate(cards_database, 1):
                    print(f"{idx}. Mã: {card.card_id} | Tên: {card.name:<20} | Điểm: {card.points:<4} | Hạng: {card.tier}")
                    
        elif choice == "2":
            print("\n--- ĐĂNG KÝ THÈ THÀNH VIÊN MỚI ---")
            card_id = input("Nhập mã thẻ: ").strip()
            
            if not MemberCard.is_valid_card_id(card_id):
                print("\nMã thẻ không hợp lệ! Định dạng chuẩn phải là RCxx (Ví dụ: RC01, RC99).")
                continue
                
            if find_card(card_id, cards_database) is not None:
                print("\nMã thẻ đã tồn tại trong hệ thống!")
                print("Vui lòng kiểm tra lại.")
                continue
                
            name = input("Nhập tên khách hàng: ").strip()
            if not name:
                print("Tên khách hàng không được để trống!")
                continue
                
            new_card = MemberCard(card_id, name)
            cards_database.append(new_card)
            
            print("\nĐăng ký thẻ thành viên thành công!")
            print(f"Mã thẻ: {new_card.card_id}")
            print(f"Tên khách hàng: {new_card.name}")
            print(f"Điểm ban đầu: {new_card.points}")
            print(f"Hạng thẻ: {new_card.tier}")
            
        elif choice == "3":
            print("\n--- KHÁCH MUA HÀNG - TÍCH ĐIỂM ---")
            card_id = input("Nhập mã thẻ: ").strip()
            card = find_card(card_id, cards_database)
            
            if card is None:
                print("Không tìm thấy mã thẻ này trong hệ thống!")
                continue
                
            try:
                bill_amount = int(input("Nhập tổng tiền hóa đơn: "))
                if bill_amount < 0: raise ValueError
            except ValueError:
                print("Số tiền hóa đơn không hợp lệ!")
                continue
            
            old_tier = card.tier
            points_earned = card.earn_points(bill_amount)
            
            print(f"\nKhách hàng: {card.name}")
            print(f"Hóa đơn: {bill_amount:,} VNĐ")
            print(f"Số điểm được tích: {points_earned}")
            print(f"Tổng điểm hiện tại: {card.points}")
            
            if old_tier == "Standard" and card.tier == "VIP":
                print("\nChúc mừng! Khách hàng đã được nâng hạng lên VIP.")
            print(f"Hạng thẻ hiện tại: {card.tier}")
            
        elif choice == "4":
            print("\n--- KHÁCH DÙNG ĐIỂM - ĐỔI ƯU ĐÃI ---")
            print(f"Tỷ giá hiện tại là: 1 điểm = {MemberCard.point_value_vnd:,} VNĐ")
            card_id = input("Nhập mã thẻ: ").strip()
            card = find_card(card_id, cards_database)
            
            if card is None:
                print("Không tìm thấy mã thẻ này trong hệ thống!")
                continue
                
            try:
                points_to_use = int(input("Nhập số điểm muốn sử dụng: "))
            except ValueError:
                print("Số điểm nhập vào phải là một số nguyên!")
                continue
                
            success, discount = card.redeem_points(points_to_use)
            
            if success:
                print(f"\nĐã trừ {points_to_use} điểm.")
                print(f"Khách hàng được giảm giá {discount:,} VNĐ vào hóa đơn!")
                print(f"Số điểm còn lại: {card.points}")
                print(f"Hạng thẻ hiện tại: {card.tier}")
            else:
                print("\nKhông thể đổi điểm!")
                print("Số điểm muốn sử dụng vượt quá số điểm hiện có hoặc không hợp lệ.")
                print(f"Điểm hiện tại của khách: {card.points}")
                print("Điểm cũ được giữ nguyên:")
                print(f"Số điểm sau giao dịch: {card.points}")
                
        elif choice == "5":
            print("\n--- CẬP NHẬT TỶ GIÁ QUY ĐỔI ĐIỂM ---")
            print(f"Tỷ giá hiện tại: 1 điểm = {MemberCard.point_value_vnd:,} VNĐ")
            
            try:
                new_value = int(input("Nhập tỷ giá mới cho 1 điểm: "))
                if new_value <= 0: raise ValueError
            except ValueError:
                print("Tỷ giá mới phải là một số nguyên dương!")
                continue
                
            MemberCard.update_point_value(new_value)
            print("\nCập nhật tỷ giá thành công!")
            print(f"Tỷ giá mới: 1 điểm = {MemberCard.point_value_vnd:,} VNĐ")
            
        elif choice == "6":
            print("\nCảm ơn bạn đã sử dụng hệ thống thẻ thành viên Rikkei Coffee!")
            break
        else:
            print("\nChức năng không hợp lệ! Vui lòng chọn lại từ 1 đến 6.")

if __name__ == "__main__":
    main()