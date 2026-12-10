COST_SUCK = 1
COST_MOVE = 2

VACUUM_CASES = {
    'A bẩn, B bẩn (A, D, D)': ('A', 'D', 'D'),
    'A bẩn, B sạch (A, D, C)': ('A', 'D', 'C'),
    'A sạch, B bẩn (A, C, D)': ('A', 'C', 'D'),
    'Máy ở B, cả hai bẩn (B, D, D)': ('B', 'D', 'D'),
    'Máy ở B, A bẩn (B, D, C)': ('B', 'D', 'C'),
    'Máy ở B, B bẩn (B, C, D)': ('B', 'C', 'D'),
}


class VacuumProblem:
    def __init__(self, initial):
        self.initial = initial

    def is_goal(self, state):
        return state[1] == 'C' and state[2] == 'C'

    def actions(self, state):
        if state[0] == 'A':
            return ['Suck', 'Right']
        return ['Suck', 'Left']

    def result(self, state, action):
        vi_tri, phong_a, phong_b = state
        if action == 'Suck':
            if vi_tri == 'A':
                phong_a = 'C'
            else:
                phong_b = 'C'
        elif action == 'Right':
            vi_tri = 'B'
        elif action == 'Left':
            vi_tri = 'A'
        return (vi_tri, phong_a, phong_b)

    def cost(self, state, action, next_state):
        if action == 'Suck':
            return COST_SUCK
        return COST_MOVE

    def h(self, state):
        dem = 0
        if state[1] == 'D':
            dem += 1
        if state[2] == 'D':
            dem += 1
        return dem


# =====================================================================
# BÀI TOÁN 8-PUZZLE
# Trạng thái (state) = tuple 9 số, đọc từ trái sang phải, trên xuống dưới.
# Số 0 là Ô TRỐNG.
#
#   (1, 2, 3, 4, 0, 6, 7, 5, 8)        vị trí (chỉ số) trong tuple:
#        1 2 3                              0 1 2
#        4 _ 6                              3 4 5
#        7 5 8                              6 7 8
#
# Thứ tự nên đọc: BƯỚC 1 -> BƯỚC 7
# =====================================================================

# BƯỚC 1: khai báo ĐÍCH cần đạt tới
GOAL_8P = (1, 2, 3, 4, 5, 6, 7, 8, 0)

# Mỗi hướng đi của ô trống làm vị trí của nó thay đổi bao nhiêu.
# Lên/xuống = cách nhau 1 hàng = 3 ô. Trái/phải = cách nhau 1 ô.
MOVES_8P = {'Up': -3, 'Down': 3, 'Left': -1, 'Right': 1}

# Các trạng thái BAN ĐẦU để chọn trên giao diện. Dạng: 'tên hiển thị': state
PUZZLE_CASES = {
    '(123 406 758)': (1, 2, 3, 4, 0, 6, 7, 5, 8),
    'Một bước (123 450 786)': (1, 2, 3, 4, 5, 0, 7, 8, 6),
    'Ba bước (123 046 758)': (1, 2, 3, 0, 4, 6, 7, 5, 8),
    'Bốn bước (013 425 786)': (0, 1, 3, 4, 2, 5, 7, 8, 6),
    'Sáu bước (413 725 086)': (4, 1, 3, 7, 2, 5, 0, 8, 6),
    'Tám bước (136 452 780)': (1, 3, 6, 4, 5, 2, 7, 8, 0),
}


class EightPuzzleProblem:
    # BƯỚC 2: lưu trạng thái ban đầu của bài toán
    # Hàm này TỰ CHẠY khi main.py tạo bài toán.
    #   initial = bàn cờ bạn chọn trên giao diện
    #   self    = bài toán đang được tạo
    def __init__(self, initial):
        self.initial = initial      # cất bàn cờ vào bài toán, để sau này BFS lấy ra dùng

    # BƯỚC 3: đã thắng chưa? (True nếu state giống hệt đích)
    def is_goal(self, state):
        return state == GOAL_8P

    # BƯỚC 4: từ state này, ô trống đi được những hướng nào?
    def actions(self, state):
        vi_tri = state.index(0)                 # ô trống (số 0) đang ở vị trí mấy
        hang, cot = vi_tri // 3, vi_tri % 3     # đổi sang hàng (0-2) và cột (0-2)
        acts = []                               # danh sách hướng đi hợp lệ
        if hang > 0:                            # không ở hàng trên cùng
            acts.append('Up')
        if hang < 2:                            # không ở hàng dưới cùng
            acts.append('Down')
        if cot > 0:                             # không ở cột trái cùng
            acts.append('Left')
        if cot < 2:                             # không ở cột phải cùng
            acts.append('Right')
        return acts

    # BƯỚC 5: đi theo hướng `action` thì bàn cờ mới trông thế nào?
    def result(self, state, action):
        vi_tri = state.index(0)                     # vị trí ô trống hiện tại
        vi_tri_moi = vi_tri + MOVES_8P[action]      # vị trí ô trống sẽ tới
        ds = list(state)                            # tuple không sửa được -> đổi sang list
        ds[vi_tri], ds[vi_tri_moi] = ds[vi_tri_moi], ds[vi_tri]   # hoán đổi 2 ô
        return tuple(ds)                            # đổi lại tuple (để bỏ vào `reached` được)

    # BƯỚC 6: đi 1 bước tốn bao nhiêu? Lên/xuống tốn 1, trái/phải tốn 2
    def cost(self, state, action, next_state):
        if action == 'Up' or action == 'Down':
            return 1
        return 2

    # BƯỚC 7 (chỉ Greedy và A* dùng): ước lượng còn cách đích bao xa.
    # Cách tính: với mỗi quân cờ, đếm số hàng và số cột phải đi để về đúng chỗ
    # (khoảng cách Manhattan), có nhân chi phí: dọc x1, ngang x2.
    def h(self, state):
        tong = 0
        for vi_tri in range(9):                 # duyệt cả 9 ô
            so = state[vi_tri]                  # quân cờ đang nằm ở ô này
            if so != 0:                         # không tính ô trống
                dich = so - 1                   # vị trí đúng của nó (số 1 -> vị trí 0)
                tong += abs(vi_tri // 3 - dich // 3) * 1 + abs(vi_tri % 3 - dich % 3) * 2
                #       |---- số hàng lệch ----|          |---- số cột lệch ----|
        return tong






PROBLEMS = {
    'Máy hút bụi 2 phòng A/B': (VacuumProblem, VACUUM_CASES),
    '8 Puzzle': (EightPuzzleProblem, PUZZLE_CASES),
}
