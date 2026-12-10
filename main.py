import threading
import time
import tkinter as tk
from tkinter import ttk

from problem import PROBLEMS
from algorithms import Node, SOLUTION, UNINFORMED, INFORMED

NHOM = {'Uninformed search': UNINFORMED, 'Informed search': INFORMED}

BG = '#d4d4d8'
CARD = '#e9e9ec'
INK = '#1d1d1f'
MUTED = '#5f6368'
BTN = '#6c7078'
BTN_DAM = '#3c3f45'
DIRTY = '#a8a29a'
CLEAN = '#e6e8ea'
DUST = '#57534e'
FONT = 'Segoe UI'

THUAT_TOAN = {**UNINFORMED, **INFORMED}


class DemProblem:
    def __init__(self, problem):
        self.problem = problem
        self.initial = problem.initial
        self.mo = 0
        self.sinh = 0

    def is_goal(self, state):
        return self.problem.is_goal(state)

    def actions(self, state):
        self.mo += 1
        return self.problem.actions(state)

    def result(self, state, action):
        self.sinh += 1
        return self.problem.result(state, action)

    def cost(self, state, action, next_state):
        return self.problem.cost(state, action, next_state)

    def h(self, state):
        return self.problem.h(state)


class App:
    def __init__(self, root):
        self.root = root
        root.title('Trần Phát 24110119 - Tìm kiếm trên máy hút bụi và 8 Puzzle')
        root.configure(bg=BG)
        self.bai = tk.StringVar(value='Máy hút bụi 2 phòng A/B')
        self.case = tk.StringVar()
        self.nhom = tk.StringVar(value='Uninformed search')
        self.algo = tk.StringVar(value='BFS')
        self.limit = tk.IntVar(value=3)
        self.speed = tk.IntVar(value=500)
        self.states = []
        self.costs = []
        self.actions = []
        self.step = 0
        self.job = None
        self.busy = False
        self.problem = None
        self.state_dau = None
        self.build()
        self.doi_bai()

    def build(self):
        st = ttk.Style()
        st.theme_use('clam')
        st.configure('.', background=BG, foreground=INK, font=(FONT, 10))
        st.configure('TFrame', background=BG)
        st.configure('TLabel', background=BG, foreground=INK)
        st.configure('TLabelframe', background=BG, bordercolor='#9a9ca2')
        st.configure('TLabelframe.Label', background=BG, foreground=INK, font=(FONT, 10, 'bold'))
        st.configure('TButton', background=BTN, foreground='white', borderwidth=0, padding=(10, 5), font=(FONT, 10, 'bold'))
        st.map('TButton', background=[('active', BTN_DAM), ('disabled', '#a9abb0')])
        st.configure('TCombobox', fieldbackground=CARD, background=CARD)
        st.configure('Horizontal.TScale', background=BG, troughcolor='#b4b6bb')
        self.root.columnconfigure(0, weight=1)
        left = ttk.Frame(self.root, padding=10)
        left.grid(row=0, column=0, sticky='n')
        right = ttk.Frame(self.root, padding=10)
        right.grid(row=0, column=1, sticky='n')

        top = ttk.Frame(left)
        top.pack(fill='x')
        ttk.Label(top, text='Bài toán:').pack(side='left')
        cb_bai = ttk.Combobox(top, textvariable=self.bai, values=list(PROBLEMS), state='readonly', width=24)
        cb_bai.pack(side='left', padx=4)
        cb_bai.bind('<<ComboboxSelected>>', lambda e: self.doi_bai())
        ttk.Label(top, text='Case:').pack(side='left', padx=(10, 0))
        self.cb_case = ttk.Combobox(top, textvariable=self.case, state='readonly', width=30)
        self.cb_case.pack(side='left', padx=4)
        self.cb_case.bind('<<ComboboxSelected>>', lambda e: self.doi_case())

        self.canvas = tk.Canvas(left, width=440, height=380, bg=CARD, highlightthickness=0)
        self.canvas.pack(pady=8)

        pb = ttk.LabelFrame(left, text='Xem lại từng bước', padding=6)
        pb.pack(fill='x')
        dk = ttk.Frame(pb)
        dk.pack()
        ttk.Button(dk, text='⏮ Đầu', width=7, command=lambda: self.goto(0)).pack(side='left', padx=2)
        ttk.Button(dk, text='◀ Lùi', width=7, command=lambda: self.goto(self.step - 1)).pack(side='left', padx=2)
        self.btn_play = ttk.Button(dk, text='▶ Chạy', width=8, command=self.toggle_play)
        self.btn_play.pack(side='left', padx=2)
        ttk.Button(dk, text='Tới ▶', width=7, command=lambda: self.goto(self.step + 1)).pack(side='left', padx=2)
        ttk.Button(dk, text='Cuối ⏭', width=7, command=lambda: self.goto(len(self.states) - 1)).pack(side='left', padx=2)
        sp = ttk.Frame(pb)
        sp.pack(fill='x', pady=(6, 0))
        ttk.Label(sp, text='Tốc độ (ms/bước):').pack(side='left')
        ttk.Scale(sp, from_=20, to=1000, variable=self.speed, orient='horizontal').pack(side='left', fill='x', expand=True)
        self.root.bind('<Left>', lambda e: self.goto(self.step - 1))
        self.root.bind('<Right>', lambda e: self.goto(self.step + 1))
        self.root.bind('<space>', lambda e: self.toggle_play())

        box = ttk.LabelFrame(right, text='Thuật toán', padding=8)
        box.pack(fill='x')
        gr = ttk.Frame(box)
        gr.pack(fill='x')
        ttk.Label(gr, text='Loại tìm kiếm:').pack(side='left')
        self.cb_nhom = ttk.Combobox(gr, textvariable=self.nhom, values=list(NHOM), state='readonly', width=20)
        self.cb_nhom.pack(side='left', padx=4)
        self.cb_nhom.bind('<<ComboboxSelected>>', lambda e: self.tao_nut_thuat_toan())
        self.khung_nut = ttk.Frame(box)
        self.khung_nut.pack(fill='x', pady=(6, 0))
        self.hang_limit = ttk.Frame(box)
        ttk.Label(self.hang_limit, text='Giới hạn độ sâu l (DLS):').pack(side='left')
        tk.Spinbox(self.hang_limit, from_=0, to=30, width=5, textvariable=self.limit).pack(side='left', padx=4)
        self.btn_all = ttk.Button(box, text='So sánh tất cả', command=self.so_sanh)
        self.btn_all.pack(side='bottom', fill='x', pady=(6, 0))
        self.cac_nut = []
        self.tao_nut_thuat_toan()

        info = ttk.LabelFrame(right, text='Kết quả', padding=8)
        info.pack(fill='x', pady=8)
        self.lbl_algo = self.nhan(info, 'Thuật toán: -')
        self.lbl_step = self.nhan(info, 'Bước: 0 / 0')
        self.lbl_cost = self.nhan(info, 'Chi phí: 0 / 0')
        self.lbl_nodes = self.nhan(info, 'Nút đã mở: -   Nút đã sinh: -')
        self.lbl_time = self.nhan(info, 'Thời gian: -')
        self.lbl_action = self.nhan(info, '')
        self.lbl_action.config(font=(FONT, 10, 'bold'))

        ttk.Label(right, text='Chuỗi hành động (bấm vào dòng để xem bước đó):').pack(anchor='w')
        lf = ttk.Frame(right)
        lf.pack(fill='both', expand=True)
        self.listbox = tk.Listbox(lf, height=14, width=46, font=('Consolas', 10), exportselection=False, activestyle='none',
                                  bg=CARD, fg=INK, relief='flat', highlightthickness=0, selectbackground=BTN_DAM, selectforeground='white')
        sb = ttk.Scrollbar(lf, command=self.listbox.yview)
        self.listbox.config(yscrollcommand=sb.set)
        self.listbox.pack(side='left', fill='both', expand=True)
        sb.pack(side='right', fill='y')
        self.listbox.bind('<<ListboxSelect>>', self.chon_dong)

        self.status = ttk.Label(self.root, text='', padding=(10, 0, 10, 8))
        self.status.grid(row=1, column=0, columnspan=2, sticky='w')

    def tao_nut_thuat_toan(self):
        for nut in self.cac_nut:
            nut.destroy()
        self.cac_nut = []
        cac_ten = list(NHOM[self.nhom.get()])
        for i, ten in enumerate(cac_ten):
            nut = ttk.Button(self.khung_nut, text=ten, width=10, command=lambda t=ten: self.chon_chay(t))
            nut.grid(row=i // 3, column=i % 3, padx=3, pady=3)
            self.cac_nut.append(nut)
        self.hang_limit.pack_forget()
        if 'DLS' in cac_ten:
            self.hang_limit.pack(fill='x', pady=(4, 0), before=self.btn_all)

    def chon_chay(self, ten):
        self.algo.set(ten)
        self.chay()

    def nhan(self, cha, chu):
        lb = ttk.Label(cha, text=chu)
        lb.pack(anchor='w')
        return lb

    def doi_bai(self):
        cac_case = PROBLEMS[self.bai.get()][1]
        self.cb_case.config(values=list(cac_case))
        self.case.set(list(cac_case)[0])
        self.doi_case()

    def doi_case(self):
        self.dung()
        # Hàm này chạy khi bạn chọn một trường hợp trên giao diện.

        # 1. Bạn chọn bài "8 Puzzle" -> lop = EightPuzzleProblem (class bên problem.py)
        #                               cac_case = PUZZLE_CASES (danh sách các bàn cờ)
        lop, cac_case = PROBLEMS[self.bai.get()]

        # 2. Lấy đúng bàn cờ bạn chọn, vd: (1, 2, 3, 4, 0, 6, 7, 5, 8)
        self.state_dau = cac_case[self.case.get()]

        # 3. Tạo bài toán với bàn cờ đó. Dòng này giống như viết:
        #       self.problem = EightPuzzleProblem((1, 2, 3, 4, 0, 6, 7, 5, 8))
        #    Python sẽ tự chạy hàm __init__ bên problem.py.
        self.problem = lop(self.state_dau)
        self.xoa_ket_qua()
        self.ve(self.state_dau)

    def xoa_ket_qua(self):
        self.states = []
        self.costs = []
        self.actions = []
        self.step = 0
        self.listbox.delete(0, 'end')
        self.lbl_algo.config(text='Thuật toán: -')
        self.lbl_step.config(text='Bước: 0 / 0')
        self.lbl_cost.config(text='Chi phí: 0 / 0')
        self.lbl_nodes.config(text='Nút đã mở: -   Nút đã sinh: -')
        self.lbl_time.config(text='Thời gian: -')
        self.lbl_action.config(text='')
        self.status.config(text='')

    def ve(self, state):
        if self.bai.get() == '8 Puzzle':
            self.ve_puzzle(state)
        else:
            self.ve_hut_bui(state)

    def ve_hut_bui(self, state):
        cv = self.canvas
        cv.delete('all')
        vi_tri = state[0]
        for i, ten in enumerate(['A', 'B']):
            x0 = 20 + i * 210
            bang = state[1 + i]
            cv.create_rectangle(x0, 60, x0 + 190, 300, fill=DIRTY if bang == 'D' else CLEAN, outline='#6c7078', width=2)
            cv.create_text(x0 + 10, 70, anchor='nw', text='Phòng ' + ten, font=(FONT, 12, 'bold'), fill=INK)
            cv.create_text(x0 + 95, 330, text='Dirty' if bang == 'D' else 'Clean', font=(FONT, 12), fill=INK)
            if bang == 'D':
                for dx, dy in [(40, 150), (70, 230), (120, 180), (150, 250), (100, 110), (50, 270), (150, 130)]:
                    cv.create_oval(x0 + dx - 5, 60 + dy - 5 - 40, x0 + dx + 5, 60 + dy + 5 - 40, fill=DUST, outline='')
            if vi_tri == ten:
                cv.create_oval(x0 + 45, 150, x0 + 145, 250, fill=BTN_DAM, outline='#1f2125', width=3)
                cv.create_oval(x0 + 82, 187, x0 + 108, 213, fill='white', outline='')
        cv.create_text(220, 25, text='State = (%s, %s, %s)' % state, font=('Consolas', 12), fill=MUTED)

    def ve_puzzle(self, state):
        cv = self.canvas
        cv.delete('all')
        for i in range(9):
            x0 = 40 + (i % 3) * 120
            y0 = 10 + (i // 3) * 120
            so = state[i]
            if so == 0:
                cv.create_rectangle(x0, y0, x0 + 112, y0 + 112, fill='#b4b6bb', outline='')
            else:
                cv.create_rectangle(x0, y0, x0 + 112, y0 + 112, fill='white', outline='#a9abb0', width=2)
                cv.create_text(x0 + 56, y0 + 56, text=str(so), font=(FONT, 36, 'bold'), fill=INK)
        cv.create_text(220, 372, text='Đích: 1 2 3 / 4 5 6 / 7 8 _', font=(FONT, 10), fill=MUTED)

    def khoa_nut(self, busy):
        self.busy = busy
        trang_thai = ['disabled'] if busy else ['!disabled']
        for nut in self.cac_nut + [self.btn_all]:
            nut.state(trang_thai)
        self.root.config(cursor='watch' if busy else '')

    def chay_nen(self, viec, xong, thong_bao):
        self.dung()
        try:
            self.gioi_han = max(0, self.limit.get())
        except tk.TclError:
            self.gioi_han = 3
            self.limit.set(3)
        self.khoa_nut(True)
        self.status.config(text=thong_bao)
        hop = {}
        luong = threading.Thread(target=lambda: hop.update(ra=viec()), daemon=True)
        luong.start()

        def hoi():
            if luong.is_alive():
                self.root.after(100, hoi)
            else:
                self.khoa_nut(False)
                xong(hop['ra'])
        hoi()

    def goi(self, ten, bai):
        if ten == 'DLS':
            return THUAT_TOAN[ten](bai, self.gioi_han)
        return THUAT_TOAN[ten](bai)

    def chay(self):
        if self.busy:
            return
        ten = self.algo.get()
        lop, cac_case = PROBLEMS[self.bai.get()]
        self.problem = lop(self.state_dau)
        bai = DemProblem(self.problem)
        self.xoa_ket_qua()
        self.ve(self.state_dau)

        def viec():
            t0 = time.perf_counter()
            ket_qua = self.goi(ten, bai)
            return ket_qua, (time.perf_counter() - t0) * 1000, bai

        self.chay_nen(viec, lambda ra: self.hien_ket_qua(ten, *ra), 'Đang chạy ' + ten + '...')

    def hien_ket_qua(self, ten, ket_qua, ms, bai):
        if ten == 'DLS':
            ten = 'DLS (l = %d)' % self.gioi_han
        self.lbl_algo.config(text='Thuật toán: ' + ten)
        self.lbl_nodes.config(text='Nút đã mở: %d   Nút đã sinh: %d' % (bai.mo, bai.sinh))
        self.lbl_time.config(text='Thời gian: %.1f ms' % ms)
        if not isinstance(ket_qua, Node):
            self.status.config(text='%s: %s' % (ten, ket_qua))
            return
        self.actions = SOLUTION(ket_qua)
        self.states = [self.problem.initial]
        self.costs = [0]
        for a in self.actions:
            tiep = self.problem.result(self.states[-1], a)
            self.costs.append(self.costs[-1] + self.problem.cost(self.states[-1], a, tiep))
            self.states.append(tiep)
        self.listbox.insert('end', '  0. (bắt đầu) ' + str(self.states[0]))
        dong = []
        for k, a in enumerate(self.actions, 1):
            dong.append('%3d. %-6s +%d  tổng=%d' % (k, a, self.costs[k] - self.costs[k - 1], self.costs[k]))
        self.listbox.insert('end', *dong)
        self.status.config(text='%s: %d bước, tổng chi phí %d' % (ten, len(self.actions), ket_qua.g))
        self.goto(0)
        self.play()

    def so_sanh(self):
        if self.busy:
            return
        lop, cac_case = PROBLEMS[self.bai.get()]
        self.xoa_ket_qua()
        self.ve(self.state_dau)

        def viec():
            cac_dong = []
            for ten in THUAT_TOAN:
                bai = DemProblem(lop(self.state_dau))
                t0 = time.perf_counter()
                ket_qua = self.goi(ten, bai)
                ms = (time.perf_counter() - t0) * 1000
                cac_dong.append((ten, ket_qua, ms, bai))
            return cac_dong

        def xong(cac_dong):
            self.lbl_algo.config(text='So sánh tất cả thuật toán')
            self.listbox.insert('end', '%-7s%6s%8s%8s%8s' % ('Tên', 'Bước', 'Chi phí', 'Mở', 'Sinh'))
            self.listbox.insert('end', '-' * 40)
            for ten, ket_qua, ms, bai in cac_dong:
                if isinstance(ket_qua, Node):
                    self.listbox.insert('end', '%-7s%6d%8d%8d%8d' % (ten, len(SOLUTION(ket_qua)), ket_qua.g, bai.mo, bai.sinh))
                else:
                    self.listbox.insert('end', '%-7s  %s' % (ten, ket_qua))
            self.listbox.insert('end', '(DLS chạy với l = %d)' % self.gioi_han)
            self.status.config(text='Chọn một thuật toán rồi bấm Chạy thuật toán để xem từng bước.')

        self.chay_nen(viec, xong, 'Đang so sánh...')

    def goto(self, i, tu_danh_sach=False):
        if not self.states:
            return
        if not tu_danh_sach:
            self.dung()
        i = max(0, min(i, len(self.states) - 1))
        self.step = i
        self.ve(self.states[i])
        tong = len(self.actions)
        self.lbl_step.config(text='Bước: %d / %d' % (i, tong))
        self.lbl_cost.config(text='Chi phí: %d / %d' % (self.costs[i], self.costs[-1]))
        if i == 0:
            self.lbl_action.config(text='Bắt đầu: ' + str(self.states[0]))
        else:
            xong = '   ✔ Đã tới đích' if i == tong else ''
            self.lbl_action.config(text='Bước %d: %s -> %s%s' % (i, self.actions[i - 1], self.states[i], xong))
        if not tu_danh_sach:
            self.listbox.selection_clear(0, 'end')
            self.listbox.selection_set(i)
        self.listbox.see(i)

    def chon_dong(self, _):
        chon = self.listbox.curselection()
        if chon and self.states:
            self.dung()
            self.goto(chon[0], tu_danh_sach=True)

    def play(self):
        if not self.states:
            return
        if self.step >= len(self.states) - 1:
            self.goto(0)
        self.btn_play.config(text='⏸ Dừng')
        self.nhip()

    def nhip(self):
        if self.step >= len(self.states) - 1:
            self.dung()
            return
        self.job = self.root.after(self.speed.get(), self.tien)

    def tien(self):
        self.job = None
        self.goto(self.step + 1)
        self.btn_play.config(text='⏸ Dừng')
        self.nhip()

    def toggle_play(self):
        if self.job:
            self.dung()
        else:
            self.play()

    def dung(self):
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None
        self.btn_play.config(text='▶ Chạy')


if __name__ == '__main__':
    root = tk.Tk()
    App(root)
    root.mainloop()
