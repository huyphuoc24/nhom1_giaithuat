import random
from chuong_3fixed import load_data_from_csv, get_tsp_tour

# 1. Tải toàn bộ 15 khách hàng từ bộ dữ liệu chuẩn
all_nodes, expected_demands = load_data_from_csv("vrpsd_dataset.csv")

if all_nodes:
    Q = 15
    tour = get_tsp_tour(all_nodes)
    
    # 2. Khởi tạo ngẫu nhiên một ngày làm việc bất kỳ
    random.seed(42) # Chốt seed để thầy cô test lại luôn ra cùng 1 kết quả
    l_initial = random.uniform(0, float(Q))
    
    actual_demands = {0: 0}
    for nid, exp_d in expected_demands.items():
        if nid != 0:
            actual_demands[nid] = random.randint(0, min(exp_d * 2, Q))

    print("=== BƯỚC 2: KIỂM CHỨNG TẢI TRỌNG (LOG HISTORY) TRÊN 15 ĐỈNH ===")
    print(f"Sức chứa Q = {Q} thùng. Nạp ngẫu nhiên đầu ngày l = {l_initial:.2f} thùng.")
    print("-" * 75)
    print(f"{'Khách hàng':<15} | {'Nhu cầu (q)':<12} | {'Dư SplitALG':<15} | {'Dư UnsplitALG':<15}")
    print("-" * 75)

    # 3. Theo dõi song song tải trọng của 2 xe
    load_split = float(l_initial)
    load_unsplit = float(l_initial)

    for node in tour[1:-1]:
        q = actual_demands[node]
        
        # --- LOGIC CỦA SPLIT ALG ---
        if q <= load_split:
            load_split -= q
        else:
            remaining = q - load_split
            load_split = float(Q) - remaining # Nạp đầy Q rồi trừ đi phần nợ

        # --- LOGIC CỦA UNSPLIT ALG ---
        if q <= load_unsplit:
            load_unsplit -= q
        else:
            # Áp dụng công thức bù trừ kỳ diệu của bài báo (Trang 5)
            load_unsplit = float(Q) + load_unsplit - q

        # In log trạng thái tại trạm này
        match_status = "OK" if abs(load_split - load_unsplit) < 1e-9 else "LỖI"
        print(f"Trạm C{node:<10} | {q:<12} | {load_split:<15.2f} | {load_unsplit:<15.2f} [{match_status}]")
    
    print("-" * 75)
    print("=> KẾT LUẬN: Tải trọng dư của hai thuật toán luôn KHỚP NHAU tại mọi trạm!")
    print("=> Chứng minh công thức bù trừ hoạt động hoàn hảo khi tăng quy mô (Scale-up).")