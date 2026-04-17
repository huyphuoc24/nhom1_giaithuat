import csv
import math
import matplotlib

matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import matplotlib.animation as animation

# tinh khoang cach giua hai diem
def calc_distance(p1, p2):
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

# doc du lieu tu file csv
def load_data_from_csv(filename="vrpsd_dataset.csv"):
    all_nodes, demands = {}, {}
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for row in csv.DictReader(f):
                nid = int(row["Node_ID"])
                all_nodes[nid] = (float(row["X_Coord"]), float(row["Y_Coord"]))
                demands[nid] = int(row["Demand"])
        return all_nodes, demands
    except FileNotFoundError:
        print("Lỗi: Không tìm thấy file vrpsd_dataset.csv. Vui lòng chạy code Chương 1 trước!")
        return None, None

# ==========================================
# HÀM MỚI BỔ SUNG: TÍNH CẬN DƯỚI LB(q)
# ==========================================
def calculate_lower_bound(all_nodes, demands, Q):
    """
    Tính cận dưới lý thuyết LB(q) theo công thức trong bài báo:
    LB(q) = (2/Q) * Tổng(q_i * d(r, i))
    Đại diện cho số chuyến đi-về kho tối thiểu bắt buộc phải chạy.
    """
    lb_q = 0.0
    depot_pos = all_nodes[0]
    
    for nid, pos in all_nodes.items():
        if nid != 0:  # Bỏ qua Trạm
            q_i = demands[nid]
            dist_to_depot = calc_distance(depot_pos, pos)
            # Tính (q_i / Q) * 2 * d(r, i)
            lb_q += (q_i / float(Q)) * 2 * dist_to_depot
            
    return lb_q

def get_tsp_tour(all_nodes):
    unvisited, tour, curr = list(all_nodes.keys())[1:], [0], 0
    while unvisited:
        nxt = min(unvisited, key=lambda n: calc_distance(all_nodes[curr], all_nodes[n]))
        tour.append(nxt)
        unvisited.remove(nxt)
        curr = nxt
    # Bổ sung dòng này để vòng TSP khép kín về lại trạm (chuẩn toán học)
    tour.append(0) 
    return tour

# thuat toan split
def simulate_split(tour, all_nodes, demands, Q):
    dist, load, curr_pos = 0.0, float(Q), all_nodes[0]
    history = [{'pos': curr_pos, 'load': load, 'action': 'Xuất phát từ Trạm'}]

    for node in tour[1:-1]: # Chỉ duyệt khách hàng (bỏ node 0 ở đầu và cuối)
        nxt_pos, q = all_nodes[node], demands[node]
        dist += calc_distance(curr_pos, nxt_pos)
        curr_pos = nxt_pos

        if q <= load:
            load -= q
            history.append({'pos': curr_pos, 'load': load, 'action': f'Giao đủ {q} hàng cho C{node}'})
        else:
            remaining = q
            while remaining > load:
                remaining -= load
                load = 0
                history.append({'pos': curr_pos, 'load': load, 'action': f'Cạn hàng tại C{node}'})

                # Về trạm nạp
                dist += calc_distance(curr_pos, all_nodes[0])
                curr_pos = all_nodes[0]
                load = float(Q)
                history.append({'pos': curr_pos, 'load': load, 'action': 'Về Trạm nạp đầy Q'})

                # Quay lại giao tiếp
                dist += calc_distance(curr_pos, nxt_pos)
                curr_pos = nxt_pos

            load -= remaining
            history.append({'pos': curr_pos, 'load': load, 'action': f'Giao nốt {remaining} hàng cho C{node}'})

    # Quay về trạm khi kết thúc lộ trình
    dist += calc_distance(curr_pos, all_nodes[0])
    history.append({'pos': all_nodes[0], 'load': load, 'action': 'Hoàn thành, về Trạm'})
    return dist, history


# thuat toan unsplit
def simulate_unsplit(tour, all_nodes, demands, Q):
    dist, load, curr_pos = 0.0, float(Q), all_nodes[0]
    history = [{'pos': curr_pos, 'load': load, 'action': 'Xuất phát từ Trạm'}]

    for node in tour[1:-1]: # Chỉ duyệt khách hàng
        nxt_pos, q = all_nodes[node], demands[node]

        # Nhìn trước
        if q > load:
            dist += calc_distance(curr_pos, all_nodes[0])
            curr_pos = all_nodes[0]
            load = float(Q)
            history.append({'pos': curr_pos, 'load': load, 'action': f'Thiếu hàng giao C{node}, quay về Trạm'})

        dist += calc_distance(curr_pos, nxt_pos)
        curr_pos = nxt_pos
        load -= q
        history.append({'pos': curr_pos, 'load': load, 'action': f'Giao trọn vẹn {q} hàng cho C{node}'})

    dist += calc_distance(curr_pos, all_nodes[0])
    history.append({'pos': all_nodes[0], 'load': load, 'action': 'Hoàn thành, về Trạm'})
    return dist, history


# ham render animation
def animate_route(all_nodes, demands, history, Q, title):
    fig, ax = plt.subplots(figsize=(10, 8))

    # 1. Vẽ nền (Trạm và Khách hàng)
    for nid, pos in all_nodes.items():
        if nid == 0:
            ax.plot(pos[0], pos[1], 'rs', markersize=14, zorder=5)
            ax.text(pos[0], pos[1] + 2, 'Depot', fontweight='bold', ha='center', color='red')
        else:
            ax.plot(pos[0], pos[1], 'bo', markersize=6, zorder=5)
            ax.text(pos[0], pos[1] + 1.5, f'C{nid}(q={demands[nid]})', fontsize=9, ha='center', color='darkblue')

    # 2. Chuẩn bị đối tượng xe và đường vẽ
    line, = ax.plot([], [], 'b--', alpha=0.5, zorder=3)
    truck, = ax.plot([], [], 'gs', markersize=12, zorder=6)  # Hình vuông xanh lá (Xe tải)

    # Bảng thông tin góc trái trên
    info_box = ax.text(0.02, 0.95, '', transform=ax.transAxes, fontsize=11,
                       bbox=dict(facecolor='white', alpha=0.9, edgecolor='black', boxstyle='round,pad=0.5'),
                       verticalalignment='top', zorder=10)

    # 3. Tạo khung hình
    frames = []
    frames_per_segment = 60

    for i in range(len(history) - 1):
        start_state = history[i]
        end_state = history[i + 1]
        p1 = start_state['pos']
        p2 = end_state['pos']

        # Nội suy quãng đường
        for j in range(frames_per_segment):
            x = p1[0] + (p2[0] - p1[0]) * j / frames_per_segment
            y = p1[1] + (p2[1] - p1[1]) * j / frames_per_segment
            frames.append({'x': x, 'y': y, 'load': start_state['load'], 'action': "Đang chạy trên đường..."})

        # Thêm khung hình lúc đến đích để cập nhật thông tin
        frames.append({'x': p2[0], 'y': p2[1], 'load': end_state['load'], 'action': end_state['action']})

    # 4. Hàm cập nhật cho mỗi khung hình
    def update(i):
        frame_data = frames[i]

        # Vẽ vệt đường đi lại
        xs_history = [f['x'] for f in frames[:i + 1]]
        ys_history = [f['y'] for f in frames[:i + 1]]
        line.set_data(xs_history, ys_history)

        # Di chuyển xe tải
        truck.set_data([frame_data['x']], [frame_data['y']])

        # Cập nhật chữ
        text = (f"[TRẠNG THÁI XE TẢI]\n"
                f"----------------------\n"
                f">> Hành động: {frame_data['action']}\n"
                f">> Hàng trên xe: {frame_data['load']} / {Q}")
        info_box.set_text(text)

        return line, truck, info_box

    # Khởi chạy Animation
    ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
    ax.grid(True, linestyle='--', alpha=0.4)

    ani = animation.FuncAnimation(fig, update, frames=len(frames), interval=60, blit=False, repeat=False)

    plt.show()


if __name__ == "__main__":
    all_nodes, demands = load_data_from_csv()
    if all_nodes:
        Q = 15
        tour = get_tsp_tour(all_nodes)

        # Chạy 2 mô phỏng
        dist_split, history_split = simulate_split(tour, all_nodes, demands, Q)
        dist_unsplit, history_unsplit = simulate_unsplit(tour, all_nodes, demands, Q)

        # Tính toán Lộ trình TSP gốc
        dist_tsp = 0.0
        for i in range(len(tour) - 1):
            dist_tsp += calc_distance(all_nodes[tour[i]], all_nodes[tour[i+1]])

        # Tính Cận dưới LB(q)
        lb_value = calculate_lower_bound(all_nodes, demands, Q)

        # IN KẾT QUẢ SO SÁNH
        print("\n=== PHÂN TÍCH TOÁN HỌC (DỰA TRÊN BÀI BÁO) ===")
        print(f"1. Chi phí Lộ trình nền tảng (Alpha TSP): {dist_tsp:.2f}")
        print(f"2. Cận dưới chi phí nạp hàng LB(q): {lb_value:.2f}")
        print(f"=> TỔNG CẬN DƯỚI LÝ THUYẾT (Sàn tối thiểu): {(dist_tsp + lb_value):.2f}")
        print("---------------------------------------------")
        
        print(f"-> Quãng đường Giao chia nhỏ (Split) thực tế: {dist_split:.2f}")
        print(f"-> Quãng đường Giao nguyên chuyến (Unsplit) thực tế: {dist_unsplit:.2f}")
        print("=============================================\n")

        print("Đang mở cửa sổ Mô phỏng Hoạt hình...")

        # Chiếu màn hình Split trước
        animate_route(all_nodes, demands, history_split, Q, "MÔ PHỎNG: GIAO HÀNG CHIA NHỎ (SPLIT)")

        # Tắt cửa sổ Split thì cửa sổ Unsplit sẽ tự động hiện ra chạy tiếp
        animate_route(all_nodes, demands, history_unsplit, Q, "MÔ PHỎNG: GIAO HÀNG NGUYÊN CHUYẾN (UNSPLIT)")