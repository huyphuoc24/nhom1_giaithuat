import math
import random
import matplotlib.pyplot as plt
import csv
import functools # Thêm thư viện để dùng cache cho Quy hoạch động

# ==========================================
# 1. TRÌNH SINH DỮ LIỆU ĐẦU VÀO (DATA GENERATOR)
# ==========================================
def generate_environment(num_customers=15, max_demand=10, grid_size=100, seed=42):
    """
    Sinh dữ liệu đầu vào cho toàn bộ đồ án (Dùng chung cho cả Chương 1, 2, 3)
    """
    random.seed(seed)  # Cố định seed để kết quả không đổi mỗi lần chạy

    # 1. Trạm (Depot) ở vị trí trung tâm (ID = 0)
    depot_coord = (grid_size / 2, grid_size / 2)

    # 2. Khách hàng (ID từ 1 đến N)
    customer_coords = {}
    base_demands = {}

    base_demands[0] = 0  # Trạm không có nhu cầu

    for i in range(1, num_customers + 1):
        x = random.uniform(0, grid_size)
        y = random.uniform(0, grid_size)
        customer_coords[i] = (x, y)
        base_demands[i] = random.randint(1, max_demand)  # Nhu cầu cơ sở

    return depot_coord, customer_coords, base_demands


def calc_distance(p1, p2):
    """Tính khoảng cách đường chim bay (Euclidean)"""
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])


# ==========================================
# 1.5. XUẤT DỮ LIỆU RA FILE CSV 
# ==========================================
def export_to_csv(all_nodes, base_demands, filename="vrpsd_dataset.csv"):
    """
    Xuất dữ liệu tọa độ và nhu cầu ra file CSV để báo cáo
    """
    with open(filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(["Node_ID", "X_Coord", "Y_Coord", "Demand", "Type"])

        for node_id, coord in all_nodes.items():
            demand = base_demands.get(node_id, 0)
            node_type = "Depot" if node_id == 0 else "Customer"
            writer.writerow([node_id, round(coord[0], 2), round(coord[1], 2), demand, node_type])

    print(f"-> Đã xuất dữ liệu thành công ra file: {filename}")


# ==========================================
# 2. GIẢI BÀI TOÁN NỀN TẢNG (TSP BẰNG NEAREST NEIGHBOR)
# ==========================================
def solve_tsp_baseline(depot_coord, customer_coords):
    """
    Giải bài toán TSP để tạo lộ trình gốc bằng thuật toán Láng giềng gần nhất.
    Lộ trình này sẽ đóng vai trò là alpha-approximate tour như trong bài báo.
    """
    all_nodes = {0: depot_coord, **customer_coords}
    unvisited = list(customer_coords.keys())

    tour = [0]  # Bắt đầu từ trạm
    current_node = 0
    total_tsp_distance = 0

    while unvisited:
        next_node = min(unvisited, key=lambda node: calc_distance(all_nodes[current_node], all_nodes[node]))
        total_tsp_distance += calc_distance(all_nodes[current_node], all_nodes[next_node])
        tour.append(next_node)
        unvisited.remove(next_node)
        current_node = next_node

    # Quay về trạm
    total_tsp_distance += calc_distance(all_nodes[current_node], all_nodes[0])
    tour.append(0)

    return tour, total_tsp_distance, all_nodes

# ==========================================
# 2.5. TÌM NGHIỆM TỐI ƯU TUYỆT ĐỐI ĐỂ TÍNH HỆ SỐ ALPHA (NEW)
# ==========================================
def solve_tsp_optimal_dp(depot_coord, customer_coords):
    """
    Sử dụng Quy hoạch động (Thuật toán Held-Karp) để tìm ra quãng đường 
    TSP ngắn nhất tuyệt đối 100%. Dùng làm mẫu số để tính hệ số Alpha.
    """
    all_nodes = {0: depot_coord, **customer_coords}
    n = len(all_nodes)
    
    # Lập ma trận khoảng cách để truy xuất nhanh
    dist_matrix = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            dist_matrix[i][j] = calc_distance(all_nodes[i], all_nodes[j])
            
    # Sử dụng lru_cache để ghi nhớ các trạng thái DP đã giải
    @functools.lru_cache(maxsize=None)
    def dp(mask, curr):
        # Nếu đã thăm đủ tất cả các đỉnh (mask toàn bit 1) -> quay về Trạm (node 0)
        if mask == (1 << n) - 1:
            return dist_matrix[curr][0]
        
        ans = float('inf')
        for nxt in range(n):
            # Nếu đỉnh nxt chưa được thăm (bit thứ nxt trong mask bằng 0)
            if not (mask & (1 << nxt)):
                # Đánh dấu đã thăm nxt và đệ quy
                ans = min(ans, dist_matrix[curr][nxt] + dp(mask | (1 << nxt), nxt))
        return ans

    # Bắt đầu từ đỉnh 0, trạng thái mask = 1 (đã thăm đỉnh 0)
    optimal_distance = dp(1, 0)
    return optimal_distance

# ==========================================
# 3. TRỰC QUAN HÓA
# ==========================================
def plot_environment(all_nodes, tour, title="Mô tả mạng lưới và Lộ trình TSP gốc"):
    plt.figure(figsize=(10, 8))

    for i in range(len(tour) - 1):
        start_node = tour[i]
        end_node = tour[i + 1]
        x_values = [all_nodes[start_node][0], all_nodes[end_node][0]]
        y_values = [all_nodes[start_node][1], all_nodes[end_node][1]]
        plt.plot(x_values, y_values, 'gray', linestyle='--', zorder=1)

    for node_id, coord in all_nodes.items():
        if node_id == 0:
            plt.scatter(coord[0], coord[1], c='red', s=200, marker='s', label='Trạm (Depot)', zorder=2)
            plt.text(coord[0], coord[1] + 2, 'Depot', fontsize=12, fontweight='bold', ha='center')
        else:
            plt.scatter(coord[0], coord[1], c='blue', s=100, zorder=2)
            plt.text(coord[0], coord[1] + 2, f'C{node_id}', fontsize=10, ha='center')

    plt.title(title, fontsize=14)
    plt.xlabel("Tọa độ X")
    plt.ylabel("Tọa độ Y")
    plt.legend()
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.show()


# ==========================================
# CHẠY THỬ CHƯƠNG 1
# ==========================================
if __name__ == "__main__":
    print("--- CHƯƠNG 1: KHỞI TẠO BÀI TOÁN & TÍNH TOÁN ALPHA ---")

    # 1. Sinh dữ liệu
    depot, customers, demands = generate_environment(num_customers=15)
    print(f"1. Tạo thành công 1 Trạm và {len(customers)} Khách hàng.")

    # 2. Giải TSP bằng Heuristic (Mô phỏng bộ khung trong bài báo)
    tsp_tour, tsp_dist, all_coords = solve_tsp_baseline(depot, customers)
    print(f"2. Lộ trình TSP theo Láng giềng gần nhất: \n   {tsp_tour}")
    print(f"   => Quãng đường TSP thực thi (Tử số): {tsp_dist:.2f}")

    # 3. Tính toán nghiệm Tối ưu Tuyệt đối (Mẫu số)
    print("\n3. Đang chạy Quy hoạch động Held-Karp để tìm nghiệm TSP tối ưu tuyệt đối...")
    optimal_tsp_dist = solve_tsp_optimal_dp(depot, customers)
    print(f"   => Quãng đường TSP tối ưu 100% (Mẫu số): {optimal_tsp_dist:.2f}")

    # 4. CHỐT CHỈ SỐ ALPHA
    alpha_empirical = tsp_dist / optimal_tsp_dist
    print(f"\n[KẾT QUẢ QUAN TRỌNG NHẤT]")
    print(f"Hệ số xấp xỉ Alpha thực nghiệm của lộ trình này là: α = {alpha_empirical:.4f}")
    print(f"(Ý nghĩa: Thuật toán định tuyến của nhóm chỉ dài hơn mức độ hoàn hảo {((alpha_empirical-1)*100):.2f}%)")
    print("-------------------------------------------------------")

    # 5. Xuất và vẽ
    print("\n4. Đang lưu dữ liệu ra file CSV...")
    export_to_csv(all_coords, demands)
    
    print("5. Đang mở biểu đồ mạng lưới...")
    plot_environment(all_coords, tsp_tour, title=f"Lộ trình TSP (Alpha = {alpha_empirical:.2f})")