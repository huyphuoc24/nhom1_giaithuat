from chuong_3fixed import load_data_from_csv, simulate_vrpsd_split, simulate_vrpsd_unsplit

# 1. Load bộ dữ liệu mini
all_nodes, expected_demands = load_data_from_csv("mini_dataset.csv")

if all_nodes:
    # 2. Thiết lập các thông số CỐ ĐỊNH theo đúng ví dụ tính tay ở Mục 3.3
    Q = 10                 # Sức chứa của xe
    l_initial = 4          # Hàng nạp ban đầu (cố định là 4, không random)
    tour = [0, 1, 2, 0]    # Lộ trình TSP cơ sở
    
    # Ép nhu cầu thực tế đúng bằng kịch bản tính tay (không dùng random)
    actual_demands = {
        0: 0,
        1: 6,  # Khách 1 cần 6 thùng
        2: 8   # Khách 2 cần 8 thùng
    }

    print("=== CHẠY KIỂM CHỨNG TÍNH TAY (MANUAL TRACE) ===")
    print(f"Lộ trình: {tour}")
    print(f"Sức chứa Q = {Q}, Hàng khởi điểm l = {l_initial}")
    print(f"Nhu cầu thực tế: Khách 1 = {actual_demands[1]}, Khách 2 = {actual_demands[2]}\n")

    # 3. Chạy 2 hàm mô phỏng
    dist_split = simulate_vrpsd_split(tour, all_nodes, actual_demands, Q, l_initial)
    dist_unsplit = simulate_vrpsd_unsplit(tour, all_nodes, actual_demands, Q, l_initial)

    # 4. In kết quả
    print("[KẾT QUẢ QUÃNG ĐƯỜNG TÍNH TOÁN TỪ CODE]")
    print(f"-> Thuật toán SplitALG (Dự kiến 65.0): {dist_split:.1f} km")
    print(f"-> Thuật toán UnsplitALG (Dự kiến 85.0): {dist_unsplit:.1f} km")
    
    if round(dist_split) == 65 and round(dist_unsplit) == 85:
        print("\n=> THÀNH CÔNG! Code đã chạy khớp 100% với logic tính tay.")
    else:
        print("\n=> THẤT BẠI! Có sự sai lệch.")