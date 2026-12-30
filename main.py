import threading
import time
import tkinter as tk
from tkinter import ttk

from problem import PROBLEMS, BEAM_K, BEAM_CASES, BELIEF_CASES, BeliefVacuumProblem, MapProblem, ABKProblem
from algorithms import Node, SOLUTION, UNINFORMED, INFORMED, LOCAL, COMPLEX, CSP

NHOM = {'Uninformed search': UNINFORMED, 'Informed search': INFORMED,
        'Local search': LOCAL, 'Complex environments': COMPLEX, 'Constraint satisfaction': CSP}
NHOM_MOI = ('Local search', 'Complex environments', 'Constraint satisfaction')
BAI_HUT_BUI = 'Máy hút bụi 2 phòng A/B'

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
MAU = {'R': '#c0564f', 'G': '#5b9365', 'B': '#4f7db3'}
VI_TRI = {'WA': (65, 160), 'NT': (185, 70), 'SA': (200, 200), 'Q': (320, 90), 'NSW': (365, 200), 'V': (275, 300), 'T': (385, 310),
          'A': (220, 80), 'B': (90, 270), 'K': (350, 270)}

THUAT_TOAN = {**UNINFORMED, **INFORMED}


def gon(state):
    return ''.join(str(x) for x in state)


def gon_belief(belief):
    return '{' + ', '.join(sorted(gon(s) for s in belief)) + '}'


def gon_mien(mien):
    return '{' + ','.join(str(x) for x in mien) + '}'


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
        self.bang_mode = False
        self.ham_value = None
        self.ten_belief = {}
        self.belief_case = tk.StringVar(value=list(BELIEF_CASES)[0])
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
        st.configure('Treeview', background=CARD, fieldbackground=CARD, foreground=INK, rowheight=22, borderwidth=0)
        st.map('Treeview', background=[('selected', BTN_DAM)], foreground=[('selected', 'white')])
        st.configure('Treeview.Heading', background=BTN, foreground='white', font=(FONT, 10, 'bold'))
        self.root.columnconfigure(0, weight=1)
        left = ttk.Frame(self.root, padding=10)
        left.grid(row=0, column=0, sticky='n')
        right = ttk.Frame(self.root, padding=10)
        right.grid(row=0, column=1, sticky='n')

        top = ttk.Frame(left)
        top.pack(fill='x')
        ttk.Label(top, text='Bài toán:').pack(side='left')
        self.cb_bai = ttk.Combobox(top, textvariable=self.bai, values=list(PROBLEMS), state='readonly', width=24)
        self.cb_bai.pack(side='left', padx=4)
        self.cb_bai.bind('<<ComboboxSelected>>', lambda e: self.doi_bai())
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
        self.cb_nhom = ttk.Combobox(gr, textvariable=self.nhom, values=list(NHOM), state='readonly', width=22)
        self.cb_nhom.pack(side='left', padx=4)
        self.cb_nhom.bind('<<ComboboxSelected>>', lambda e: self.doi_nhom())
        self.khung_nut = ttk.Frame(box)
        self.khung_nut.pack(fill='x', pady=(6, 0))
        self.hang_limit = ttk.Frame(box)
        ttk.Label(self.hang_limit, text='Giới hạn độ sâu l (DLS):').pack(side='left')
        tk.Spinbox(self.hang_limit, from_=0, to=30, width=5, textvariable=self.limit).pack(side='left', padx=4)
        self.hang_belief = ttk.Frame(box)
        ttk.Label(self.hang_belief, text='Case belief:').pack(side='left')
        cb_belief = ttk.Combobox(self.hang_belief, textvariable=self.belief_case, values=list(BELIEF_CASES), state='readonly', width=38)
        cb_belief.pack(side='left', padx=4)
        cb_belief.bind('<<ComboboxSelected>>', lambda e: self.doi_case())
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

        self.lbl_ds = ttk.Label(right, text='Chuỗi hành động (bấm vào dòng để xem bước đó):')
        self.lbl_ds.pack(anchor='w')
        lf = ttk.Frame(right)
        lf.pack(fill='both', expand=True)
        self.lf = lf
        self.lf_bang = ttk.Frame(right, width=560, height=300)
        self.lf_bang.grid_propagate(False)
        self.lf_bang.grid_rowconfigure(0, weight=1)
        self.lf_bang.grid_columnconfigure(0, weight=1)
        self.tree = ttk.Treeview(self.lf_bang, show='headings', selectmode='browse')
        vsb = ttk.Scrollbar(self.lf_bang, command=self.tree.yview)
        hsb = ttk.Scrollbar(self.lf_bang, orient='horizontal', command=self.tree.xview)
        self.tree.config(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        self.tree.bind('<<TreeviewSelect>>', self.chon_hang)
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
            nut = ttk.Button(self.khung_nut, text=ten, width=max(10, len(ten) + 2), command=lambda t=ten: self.chon_chay(t))
            nut.grid(row=i // 3, column=i % 3, padx=3, pady=3)
            self.cac_nut.append(nut)
        self.hang_limit.pack_forget()
        self.hang_belief.pack_forget()
        self.btn_all.pack_forget()
        if self.nhom.get() not in NHOM_MOI:
            self.btn_all.pack(side='bottom', fill='x', pady=(6, 0))
        if 'Belief state' in cac_ten:
            self.hang_belief.pack(fill='x', pady=(4, 0))
        if 'DLS' in cac_ten:
            self.hang_limit.pack(fill='x', pady=(4, 0), before=self.btn_all)

    def doi_nhom(self):
        self.dung()
        self.tao_nut_thuat_toan()
        la_csp = self.nhom.get() == 'Constraint satisfaction'
        self.hien_khung(self.nhom.get() == 'Local search' or la_csp)
        self.xoa_ket_qua()
        self.cb_bai.config(state='disabled' if la_csp else 'readonly')
        self.cb_case.config(state='disabled' if la_csp else 'readonly')
        if la_csp:
            self.problem = MapProblem()
            self.ve(self.csp_dau())
        else:
            self.ve(self.state_dau)

    def hien_khung(self, bang):
        self.lf.pack_forget()
        self.lf_bang.pack_forget()
        if bang:
            self.lbl_ds.config(text='Bảng từng vòng (bấm vào dòng để xem vòng đó):')
            self.lf_bang.pack(fill='both', expand=True)
        else:
            if self.nhom.get() == 'Complex environments':
                self.lbl_ds.config(text='Cây kế hoạch:')
            else:
                self.lbl_ds.config(text='Chuỗi hành động (bấm vào dòng để xem bước đó):')
            self.lf.pack(fill='both', expand=True)

    def chon_chay(self, ten):
        self.algo.set(ten)
        if self.nhom.get() in NHOM_MOI:
            self.chay_moi(ten)
        else:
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

        lop, cac_case = PROBLEMS[self.bai.get()]

        self.state_dau = cac_case[self.case.get()]

        self.problem = lop(self.state_dau)
        self.xoa_ket_qua()
        self.ve(self.state_dau)

    def xoa_ket_qua(self):
        self.states = []
        self.costs = []
        self.actions = []
        self.step = 0
        self.listbox.delete(0, 'end')
        self.tree.delete(*self.tree.get_children())
        self.bang_mode = False
        self.ten_belief = {}
        self.lbl_algo.config(text='Thuật toán: -')
        self.lbl_step.config(text='Bước: 0 / 0')
        self.lbl_cost.config(text='Chi phí: 0 / 0')
        self.lbl_nodes.config(text='Nút đã mở: -   Nút đã sinh: -')
        self.lbl_time.config(text='Thời gian: -')
        self.lbl_action.config(text='')
        self.status.config(text='')

    def ve(self, state):
        if isinstance(state, frozenset):
            self.ve_belief(state)
        elif isinstance(state, dict):
            self.ve_csp(state)
        elif self.bai.get() == '8 Puzzle':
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

    def ve_belief(self, belief):
        cv = self.canvas
        cv.delete('all')
        cv.create_text(220, 16, text='Belief gồm %d trạng thái' % len(belief), font=(FONT, 11, 'bold'), fill=INK)
        for k, state in enumerate(sorted(belief)):
            x0 = 14 + (k % 2) * 214
            y0 = 34 + (k // 2) * 86
            for i, ten in enumerate(['A', 'B']):
                bang = state[1 + i]
                x = x0 + i * 82
                cv.create_rectangle(x, y0, x + 78, y0 + 62, fill=DIRTY if bang == 'D' else CLEAN, outline='#6c7078', width=2)
                cv.create_text(x + 6, y0 + 4, anchor='nw', text=ten, font=(FONT, 9, 'bold'), fill=INK)
                if bang == 'D':
                    for dx, dy in [(20, 44), (58, 50), (46, 24)]:
                        cv.create_oval(x + dx - 3, y0 + dy - 3, x + dx + 3, y0 + dy + 3, fill=DUST, outline='')
                if state[0] == ten:
                    cv.create_oval(x + 25, y0 + 17, x + 53, y0 + 45, fill=BTN_DAM, outline='#1f2125', width=2)
            cv.create_text(x0 + 172, y0 + 31, anchor='w', text=gon(state), font=('Consolas', 11, 'bold'), fill=INK)

    def csp_dau(self):
        return {'assignment': {}, 'domains': self.problem.domains, 'xet': [], 'dem': '', 'mo_ta': ''}

    def ve_csp(self, state):
        cv = self.canvas
        cv.delete('all')
        neighbors = self.problem.neighbors
        assignment = state['assignment']
        xet = state['xet']
        for var in neighbors:
            for n in neighbors[var]:
                cv.create_line(*VI_TRI[var], *VI_TRI[n], fill='#9a9ca2', width=2)
        if len(xet) == 2:
            cv.create_line(*VI_TRI[xet[0]], *VI_TRI[xet[1]], fill=BTN_DAM, width=5)
        for var in neighbors:
            x, y = VI_TRI[var]
            mau, chu = 'white', INK
            if var in assignment:
                mau, chu = MAU[assignment[var]], 'white'
            day = 4 if var in xet else 2
            cv.create_oval(x - 26, y - 26, x + 26, y + 26, fill=mau, outline=BTN_DAM if var in xet else BTN, width=day)
            cv.create_text(x, y, text=var, font=(FONT, 12, 'bold'), fill=chu)
            mien = [assignment[var]] if var in assignment else state['domains'][var]
            chu_mien = cv.create_text(x, y + 38, text=gon_mien(mien), font=('Consolas', 11), fill=INK)
            nen = cv.create_rectangle(cv.bbox(chu_mien), fill=CARD, outline='')
            cv.tag_raise(chu_mien, nen)
        if 'A' in neighbors:
            rang_buoc = 'Ràng buộc: A < B, B < K, A ≠ K'
        else:
            rang_buoc = 'Ràng buộc: hai vùng kề nhau khác màu (R, G, B)'
        cv.create_text(220, 366, text=rang_buoc, font=(FONT, 10), fill=MUTED)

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

    def chay_moi(self, ten):
        if self.busy:
            return
        ten_bai = self.bai.get()
        lop, cac_case = PROBLEMS[ten_bai]
        self.xoa_ket_qua()
        if ten == 'Beam search':
            dau = BEAM_CASES[ten_bai]
            self.problem = lop(dau[0])
            self.ve(dau[0])
        elif ten == 'Belief state':
            dau = None
            self.problem = BeliefVacuumProblem(BELIEF_CASES[self.belief_case.get()])
            self.ve(self.problem.initial)
        elif ten in CSP:
            dau = None
            self.problem = ABKProblem() if ten == 'AC-3' else MapProblem()
            self.ve(self.csp_dau())
        else:
            dau = None
            if ten_bai != BAI_HUT_BUI:
                self.status.config(text='%s chỉ chạy trên bài máy hút bụi.' % ten)
                return
            self.problem = lop(self.state_dau)
            self.ve(self.state_dau)
        problem = self.problem

        def viec():
            log = []
            t0 = time.perf_counter()
            if ten == 'Hill-climbing':
                ket_qua = LOCAL['Hill-climbing'](problem, log)
            elif ten == 'Beam search':
                ket_qua = LOCAL['Beam search'](problem, BEAM_K, dau, log)
            elif ten == 'Annealing':
                ket_qua = LOCAL['Annealing'](problem, log=log)
            elif ten == 'Belief state':
                ket_qua = COMPLEX['Belief state'](problem, log)
            elif ten in CSP:
                ket_qua = CSP[ten](problem, log)
            else:
                ket_qua = COMPLEX['AND-OR'](problem)
            return ket_qua, log, (time.perf_counter() - t0) * 1000

        self.chay_nen(viec, lambda ra: self.hien_moi(ten, *ra), 'Đang chạy ' + ten + '...')

    def hien_moi(self, ten, ket_qua, log, ms):
        self.lbl_algo.config(text='Thuật toán: ' + ten)
        self.lbl_time.config(text='Thời gian: %.1f ms' % ms)
        if ten == 'AND-OR':
            self.hien_khung(False)
            self.hien_and_or(ket_qua)
            return
        self.hien_khung(True)
        self.lbl_nodes.config(text='Số vòng: %d' % len(log))
        so_vong = len(log)
        if ten in CSP:
            so_vong = len(log) - 1
            self.lbl_nodes.config(text='Số vòng: %d' % so_vong)
            if ten == 'AC-3':
                cot, hang, states, ket = self.bang_ac3(ket_qua, log)
            else:
                cot, hang, states, ket = self.bang_bt(ket_qua, log)
        elif ten == 'Belief state':
            ten_belief = {}

            def dat_ten(b):
                if b in ten_belief:
                    return ten_belief[b]
                ten_belief[b] = chr(ord('A') + len(ten_belief))
                return ten_belief[b] + ' = ' + gon_belief(b)

            cot = [('node', 'Node', 110), ('frontier', 'Frontier', 470), ('explored', 'Explored', 190)]
            hang = []
            states = []
            for node, frontier, explored, dich in log:
                cot_node = '-' if node is None else ten_belief[node]
                cot_frontier = ', '.join(dat_ten(b) for b in frontier)
                cot_explored = ', '.join(sorted(ten_belief[b] for b in explored))
                hang.append((cot_node, cot_frontier, cot_explored))
                if node is None:
                    states.append(self.problem.initial)
                else:
                    states.append(node)
                if dich is not None:
                    hang.append((dat_ten(dich) + '  (đích)', cot_frontier, cot_explored))
                    states.append(dich)
            self.ten_belief = ten_belief
            if ket_qua == 'failure':
                ket = 'failure'
            else:
                ket = 'kế hoạch: %s -> %s' % (', '.join(ket_qua), gon_belief(states[-1]))
            self.lbl_nodes.config(text='Số belief đã sinh: %d' % len(ten_belief))
        elif ten == 'Hill-climbing':
            self.ham_value = self.problem.value_hc
            cot = [('vong', 'Vòng', 45), ('hien_tai', 'Hiện tại (value)', 110), ('hang_xom', 'Hàng xóm (value)', 270), ('chon', 'Được chọn', 90)]
            hang = []
            states = []
            for i, (cur, neighbors, chon) in enumerate(log):
                hang.append((i + 1, '%s (%d)' % (gon(cur), self.ham_value(cur)),
                             '  '.join('%s (%d)' % (gon(s), v) for s, v in neighbors),
                             gon(chon) if chon else 'dừng'))
                states.append(cur)
            ket = 'cực đại cục bộ: %s' % gon(ket_qua)
        elif ten == 'Beam search':
            self.ham_value = self.problem.value
            cot = [('vong', 'Vòng', 45), ('hien_tai', 'Trạng thái hiện tại', 170), ('hang_xom', 'Successors (value)', 300), ('chon', 'k trạng thái tốt nhất', 170)]
            hang = []
            states = []
            for i, (cur, succ, chon) in enumerate(log):
                hang.append((i + 1, '  '.join('%s (%d)' % (gon(s), self.ham_value(s)) for s in cur),
                             '  '.join('%s (%d)' % (gon(s), v) for s, v in succ),
                             '  '.join(gon(s) for s in chon)))
                states.append(cur[0])
            if ket_qua != 'failure':
                states[-1] = ket_qua
                ket = 'đích: %s' % gon(ket_qua)
            else:
                ket = 'failure'
        else:
            self.ham_value = self.problem.value
            cot = [('vong', 'T', 55), ('hien_tai', 'current -> next', 190), ('hang_xom', 'delta', 50), ('chon', 'P', 60), ('r', 'r', 60), ('kq', 'Kết quả', 90)]
            hang = []
            states = []
            for T, cur, nxt, delta, P, r, nhan in log:
                hang.append(('%.3f' % T, '%s -> %s' % (gon(cur), gon(nxt)), delta, '%.3f' % P,
                             '-' if r is None else '%.3f' % r, 'nhận' if nhan else 'không nhận'))
                states.append(cur)
            states.append(ket_qua)
            ket = 'trạng thái cuối: %s' % gon(ket_qua)
        self.tree.config(columns=[c[0] for c in cot])
        for ma, tieu_de, rong in cot:
            self.tree.heading(ma, text=tieu_de)
            self.tree.column(ma, width=rong, stretch=False, anchor='w')
        for h in hang:
            self.tree.insert('', 'end', values=h)
        self.states = states
        self.actions = [''] * (len(states) - 1)
        self.costs = [0] * len(states)
        self.bang_mode = True
        self.status.config(text='%s: %d vòng, %s' % (ten, so_vong, ket))
        self.goto(0)
        self.play()

    def bang_bt(self, ket_qua, log):
        cot = [('bien', 'Biến', 50), ('gia_tri', 'Giá trị thử', 85), ('kq', 'Kết quả', 85), ('assignment', 'Assignment', 310), ('mien', 'Miền các biến', 520)]
        hang = []
        states = []
        for var, value, kq, assignment, domains in log:
            cot_gan = ', '.join('%s=%s' % (v, assignment[v]) for v in assignment)
            cot_mien = '  '.join('%s%s' % (v, gon_mien([assignment[v]] if v in assignment else domains[v])) for v in domains)
            hang.append((var or '-', value or '-', kq, '{' + cot_gan + '}', cot_mien))
            mo_ta = 'Bắt đầu' if var is None else 'Thử %s = %s: %s' % (var, value, kq)
            states.append({'assignment': assignment, 'domains': domains, 'xet': [var],
                           'dem': 'Đã gán: %d / %d biến' % (len(assignment), len(domains)), 'mo_ta': mo_ta})
        if ket_qua == 'failure':
            ket = 'failure'
        else:
            ket = ', '.join('%s=%s' % (v, ket_qua[v]) for v in ket_qua)
        return cot, hang, states, ket

    def bang_ac3(self, ket_qua, log):
        cot = [('cung', 'Cung đang xét', 105), ('xoa', 'Giá trị bị xóa', 100), ('a', 'D(A)', 65), ('b', 'D(B)', 65), ('k', 'D(K)', 65), ('queue', 'Queue', 330)]
        hang = []
        states = []
        for cung, xoa, domains, queue in log:
            ten_cung = '-' if cung is None else '(%s,%s)' % cung
            cot_xoa = ', '.join(str(x) for x in xoa) or '-'
            hang.append((ten_cung, cot_xoa, gon_mien(domains['A']), gon_mien(domains['B']), gon_mien(domains['K']),
                         ' '.join('(%s,%s)' % c for c in queue) or 'rỗng'))
            if cung is None:
                mo_ta = 'Bắt đầu'
            elif xoa:
                mo_ta = 'Xét cung %s: xóa %s khỏi D(%s)' % (ten_cung, cot_xoa, cung[0])
            else:
                mo_ta = 'Xét cung %s: không xóa gì' % ten_cung
            states.append({'assignment': {}, 'domains': domains, 'xet': cung or [],
                           'dem': 'Số cung trong queue: %d' % len(queue), 'mo_ta': mo_ta})
        if [] in ket_qua.values():
            ket = 'vô nghiệm'
        else:
            ket = ', '.join('%s=%s' % (v, ket_qua[v]) for v in ket_qua)
        return cot, hang, states, ket

    def hien_and_or(self, ket_qua):
        self.lbl_step.config(text='')
        self.lbl_cost.config(text='')
        self.lbl_nodes.config(text='')
        if ket_qua == 'failure':
            self.status.config(text='AND-OR: failure')
            return
        ds = []
        self.dong_cay(self.state_dau, ket_qua, '', ds)
        self.listbox.insert('end', *ds)
        self.status.config(text='AND-OR: tìm được kế hoạch có điều kiện')

    def dong_cay(self, state, plan, lui, ds):
        if plan == []:
            ds.append('%sOR %s: đích, kế hoạch rỗng' % (lui, gon(state)))
            return
        action, ands = plan
        ds.append('%sOR %s: chọn %s' % (lui, gon(state), action))
        ds.append('%s  AND: xét %d kết quả' % (lui, len(ands)))
        for s, p in ands.items():
            self.dong_cay(s, p, lui + '    ', ds)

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
        if self.bang_mode and isinstance(self.states[i], dict):
            ket = '   (kết thúc)' if i == tong else ''
            self.lbl_cost.config(text=self.states[i]['dem'])
            self.lbl_action.config(text=self.states[i]['mo_ta'] + ket)
            hang = self.tree.get_children()
            if not tu_danh_sach:
                self.tree.selection_set(hang[i])
            self.tree.see(hang[i])
            return
        if self.bang_mode and self.ten_belief:
            b = self.states[i]
            self.lbl_cost.config(text='Số trạng thái trong belief: %d' % len(b))
            ket = '   (đích)' if i == tong else ''
            self.lbl_action.config(text='Đang xét %s = %s%s' % (self.ten_belief[b], gon_belief(b), ket))
            hang = self.tree.get_children()
            if not tu_danh_sach:
                self.tree.selection_set(hang[i])
            self.tree.see(hang[i])
            return
        if self.bang_mode:
            self.lbl_cost.config(text='Value: %d' % self.ham_value(self.states[i]))
            ket = '   (kết thúc)' if i == tong else ''
            self.lbl_action.config(text='Trạng thái: %s%s' % (gon(self.states[i]), ket))
            hang = self.tree.get_children()
            if i < len(hang):
                if not tu_danh_sach:
                    self.tree.selection_set(hang[i])
                self.tree.see(hang[i])
            return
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

    def chon_hang(self, _):
        chon = self.tree.selection()
        if chon and self.states and self.tree.index(chon[0]) != self.step:
            self.dung()
            self.goto(self.tree.index(chon[0]), tu_danh_sach=True)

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
