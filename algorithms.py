# =====================================================================
# TỔNG QUAN
# File này cài đặt các thuật toán TÌM KIẾM theo pseudocode sách AIMA.
# Ý tưởng chung của mọi thuật toán:
#   1. Bắt đầu từ trạng thái ban đầu (problem.initial).
#   2. Giữ một "frontier" = danh sách các nút đang chờ được mở.
#   3. Lấy 1 nút ra -> kiểm tra có phải đích không -> nếu chưa thì sinh
#      các nút con (EXPAND) và bỏ vào frontier.
#   4. Lặp lại tới khi gặp đích (trả về Node) hoặc hết nút (trả 'failure').
# Điểm khác nhau giữa các thuật toán CHỈ LÀ: frontier là loại cấu trúc gì
# (queue / stack / heap) => quyết định thứ tự nút nào được mở trước.
#
# VÍ DỤ CHẠY (đồ thị: A->B, A->C, B->D, C->D ; đích là D)
#   BFS : frontier=[A] -> mở A, thêm B,C -> mở B, thêm D -> D là đích. Dừng.
#         Đường đi: A->B->D (duyệt theo từng tầng).
#   DFS : stack=[A] -> pop A, push B,C -> pop C (vào sau ra trước),
#         push D -> pop D là đích. Đường đi: A->C->D (đi sâu trước).
#
# CÁCH GỌI TỪ BÊN NGOÀI (UI / main):
#   node = BFS(problem)           # hoặc UNINFORMED['BFS'](problem)
#   if node != 'failure':
#       path = SOLUTION(node)     # danh sách các hành động từ đầu tới đích
#       cost = node.g             # tổng chi phí đường đi
#
# Đối tượng `problem` phải có:
#   .initial            trạng thái đầu
#   .is_goal(s)         s có phải đích không
#   .actions(s)         các hành động hợp lệ tại s
#   .result(s, a)       trạng thái mới sau khi làm a tại s
#   .cost(s, a, s2)     chi phí của bước đi đó
#   .h(s)               heuristic (ước lượng tới đích; chỉ Greedy & A* cần)
# =====================================================================

import heapq                      # heap = hàng đợi ưu tiên (lấy phần tử nhỏ nhất ra trước)
from collections import deque     # deque = hàng đợi 2 đầu, popleft() nhanh -> dùng cho BFS


class Node:
    """Một nút trong CÂY tìm kiếm (khác với 'state': nhiều nút có thể cùng state
    nhưng đi bằng đường khác nhau)."""
    def __init__(self, state, parent=None, action=None, g=0, depth=0):
        self.state = state    # trạng thái bài toán tại nút này
        self.parent = parent  # nút cha (để lần ngược ra đường đi)
        self.action = action  # hành động đã làm từ cha để tới nút này
        self.g = g            # g = tổng chi phí từ trạng thái đầu tới nút này
        self.depth = depth    # độ sâu (số bước từ gốc)


def EXPAND(problem, node):
    """Sinh ra tất cả nút CON của `node`.
    Dùng yield (generator): mỗi lần lặp mới tạo 1 nút con, không tạo cả list."""
    s = node.state
    for a in problem.actions(s):                 # thử từng hành động hợp lệ
        s2 = problem.result(s, a)                # trạng thái mới sau hành động
        g = node.g + problem.cost(s, a, s2)      # chi phí cộng dồn = cha + bước này
        yield Node(s2, node, a, g, node.depth + 1)


def SOLUTION(node):
    """Từ nút ĐÍCH, đi ngược lên gốc qua .parent để lấy danh sách hành động."""
    actions = []
    while node.parent is not None:   # nút gốc có parent=None -> dừng ở đó
        actions.append(node.action)  # lưu hành động (đang đi từ đích lùi về)
        node = node.parent
    actions.reverse()                # đảo lại thành thứ tự đầu -> đích
    return actions


# ---------------------------------------------------------------------
# BFS - Tìm theo chiều RỘNG (từng tầng một)
# Frontier = hàng đợi FIFO (vào trước ra trước).
# Cho đường đi ÍT BƯỚC nhất (tối ưu nếu mọi bước có chi phí bằng nhau).
# ---------------------------------------------------------------------
def BFS(problem):
    node = Node(problem.initial)
    if problem.is_goal(node.state): return node    # đầu đã là đích thì xong
    frontier = deque([node])                       # hàng đợi, chứa nút đầu
    reached = {problem.initial}                    # tập trạng thái ĐÃ gặp (tránh lặp/vòng)
    while frontier:                                # còn nút chờ thì còn chạy
        node = frontier.popleft()                  # lấy nút ở ĐẦU hàng (cũ nhất)
        for child in EXPAND(problem, node):
            s = child.state
            if problem.is_goal(s): return child    # kiểm tra đích ngay khi SINH nút -> sớm hơn
            if s not in reached:                   # trạng thái mới chưa gặp
                reached.add(s)
                frontier.append(child)             # xếp vào CUỐI hàng
    return 'failure'                               # hết nút mà không thấy đích


# ---------------------------------------------------------------------
# DFS - Tìm theo chiều SÂU (đi sâu hết nhánh rồi mới quay lại)
# Frontier = stack LIFO (vào sau ra trước). Dùng list: append / pop().
# KHÔNG đảm bảo đường ngắn nhất, nhưng tốn ít bộ nhớ.
# ---------------------------------------------------------------------
def DFS(problem):
    frontier = [Node(problem.initial)]             # stack
    reached = {problem.initial}
    while frontier:
        node = frontier.pop()                      # lấy nút ở CUỐI (vừa mới thêm) -> đi sâu
        if problem.is_goal(node.state): return node  # kiểm tra đích khi LẤY RA
        for child in EXPAND(problem, node):
            if child.state not in reached:
                reached.add(child.state)
                frontier.append(child)
    return 'failure'


# ---------------------------------------------------------------------
# UCS - Uniform Cost Search: luôn mở nút có CHI PHÍ g NHỎ NHẤT
# Frontier = heap. Mỗi phần tử là (g, dem, node):
#   - g   : khóa ưu tiên, nhỏ nhất ra trước
#   - dem : số đếm tăng dần để PHÁ HÒA khi 2 nút cùng g
#           (nếu không, Python sẽ cố so sánh 2 Node và báo lỗi)
# Cho đường đi RẺ nhất (tối ưu theo chi phí).
# ---------------------------------------------------------------------
def UCS(problem):
    node = Node(problem.initial, g=0)
    dem = 0
    frontier = [(node.g, dem, node)]
    reached = {problem.initial: node}              # dict: state -> nút TỐT NHẤT đã biết
    while frontier:
        node = heapq.heappop(frontier)[2]          # lấy nút g nhỏ nhất; [2] = lấy phần node
        if problem.is_goal(node.state): return node  # pop ra mới kiểm tra đích (đảm bảo tối ưu)
        for child in EXPAND(problem, node):
            s = child.state
            # thêm nếu chưa gặp state này, HOẶC tìm được đường tới nó rẻ hơn trước
            if s not in reached or child.g < reached[s].g:
                reached[s] = child                 # ghi nhận đường tốt hơn
                dem += 1
                heapq.heappush(frontier, (child.g, dem, child))
    return 'failure'


# ---------------------------------------------------------------------
# DLS - Depth-Limited Search: DFS nhưng CẤM đi sâu quá `limit`
# Tránh bị kẹt ở nhánh vô hạn. Viết bằng đệ quy.
# ---------------------------------------------------------------------
def DLS(problem, limit):
    return RECURSIVE_DLS(Node(problem.initial), problem, limit)


def RECURSIVE_DLS(node, problem, limit):
    if problem.is_goal(node.state): return node    # gặp đích -> trả về
    if limit == 0: return 'cutoff'                 # hết "ngân sách" độ sâu -> bị cắt (chưa chắc vô nghiệm)
    cutoff_occurred = False
    for child in EXPAND(problem, node):
        result = RECURSIVE_DLS(child, problem, limit - 1)   # đi sâu thêm 1 tầng, limit giảm 1
        if result == 'cutoff': cutoff_occurred = True       # nhánh này bị cắt, nhớ lại
        elif result != 'failure': return result             # tìm thấy đích -> trả lên luôn
    if cutoff_occurred: return 'cutoff'   # có nhánh bị cắt -> có thể tăng limit sẽ thấy
    return 'failure'                      # mọi nhánh đều cụt hẳn -> chắc chắn không có nghiệm


# ---------------------------------------------------------------------
# IDS - Iterative Deepening Search: chạy DLS với limit = 0, 1, 2, 3...
# Gộp ưu điểm: đường ít bước như BFS + tốn ít bộ nhớ như DFS.
# Chạy: DLS(0) cutoff -> DLS(1) cutoff -> ... -> DLS(k) thấy đích -> dừng.
# ---------------------------------------------------------------------
def IDS(problem):
    depth = 0
    while True:
        result = DLS(problem, depth)
        if result != 'cutoff': return result   # là Node (thấy đích) hoặc 'failure' -> dừng
        depth += 1                             # vẫn 'cutoff' -> nới giới hạn thêm 1 rồi thử lại


# ---------------------------------------------------------------------
# BEST_FIRST_SEARCH - Khung chung cho thuật toán CÓ THÔNG TIN
# Giống UCS, chỉ khác khóa ưu tiên: dùng f(node) do ta truyền vào
# thay vì cố định là g. Nút có f nhỏ nhất được mở trước.
# ---------------------------------------------------------------------
def BEST_FIRST_SEARCH(problem, f):
    node = Node(problem.initial, g=0)
    dem = 0
    frontier = [(f(node), dem, node)]              # (độ ưu tiên f, số đếm phá hòa, nút)
    reached = {problem.initial: node}
    while frontier:
        node = heapq.heappop(frontier)[2]          # nút f nhỏ nhất
        if problem.is_goal(node.state): return node
        for child in EXPAND(problem, node):
            s = child.state
            if s not in reached or child.g < reached[s].g:   # chưa gặp hoặc có đường rẻ hơn
                reached[s] = child
                dem += 1
                heapq.heappush(frontier, (f(child), dem, child))
    return 'failure'


# Greedy: f(n) = h(n) -> chỉ nhìn ước lượng còn lại tới đích.
# Nhanh, nhưng có thể ra đường KHÔNG tối ưu.
def GREEDY_BEST_FIRST(problem):
    return BEST_FIRST_SEARCH(problem, f=lambda n: problem.h(n.state))


# A*: f(n) = g(n) + h(n) = (chi phí đã đi) + (ước lượng còn lại).
# Tối ưu nếu h "admissible" (không bao giờ ước lượng cao hơn chi phí thật).
def A_STAR(problem):
    return BEST_FIRST_SEARCH(problem, f=lambda n: n.g + problem.h(n.state))


# Bảng tra tên -> hàm, để UI chọn thuật toán theo tên.
# VD: UNINFORMED['BFS'](problem)  /  INFORMED['A*'](problem)
# Lưu ý: 'DLS' cần thêm tham số limit nên gọi DLS(problem, limit).
UNINFORMED = {'BFS': BFS, 'DFS': DFS, 'UCS': UCS, 'DLS': DLS, 'IDS': IDS}
INFORMED = {'Greedy': GREEDY_BEST_FIRST, 'A*': A_STAR}
