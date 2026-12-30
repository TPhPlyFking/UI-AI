import random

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

    def random_state(self):
        return (random.choice(['A', 'B']), random.choice(['C', 'D']), random.choice(['C', 'D']))

    def value(self, state):
        return (state[1] == 'C') + (state[2] == 'C')

    def value_hc(self, state):
        vi_tri, phong_a, phong_b = state
        diem = 2 * self.value(state)
        if vi_tri == 'A' and phong_a == 'D':
            diem += 1
        if vi_tri == 'B' and phong_b == 'D':
            diem += 1
        return diem

    def results(self, state, action):
        vi_tri, phong_a, phong_b = state
        if action == 'Right':
            return [('B', phong_a, phong_b)]
        if action == 'Left':
            return [('A', phong_a, phong_b)]
        if vi_tri == 'A':
            if phong_a == 'D':
                res = [('A', 'C', phong_b), ('A', 'C', 'C')]
            else:
                res = [('A', 'C', phong_b), ('A', 'D', phong_b)]
        else:
            if phong_b == 'D':
                res = [('B', phong_a, 'C'), ('B', 'C', 'C')]
            else:
                res = [('B', phong_a, 'C'), ('B', phong_a, 'D')]
        ds = []
        for s in res:
            if s not in ds:
                ds.append(s)
        return ds


GOAL_8P = (1, 2, 3, 4, 5, 6, 7, 8, 0)

MOVES_8P = {'Up': -3, 'Down': 3, 'Left': -1, 'Right': 1}

PUZZLE_CASES = {
    '(123 406 758)': (1, 2, 3, 4, 0, 6, 7, 5, 8),
    'Một bước (123 450 786)': (1, 2, 3, 4, 5, 0, 7, 8, 6),
    'Ba bước (123 046 758)': (1, 2, 3, 0, 4, 6, 7, 5, 8),
    'Bốn bước (013 425 786)': (0, 1, 3, 4, 2, 5, 7, 8, 6),
    'Sáu bước (413 725 086)': (4, 1, 3, 7, 2, 5, 0, 8, 6),
    'Tám bước (136 452 780)': (1, 3, 6, 4, 5, 2, 7, 8, 0),
}


class EightPuzzleProblem:
    def __init__(self, initial):
        self.initial = initial

    def is_goal(self, state):
        return state == GOAL_8P

    def actions(self, state):
        vi_tri = state.index(0)
        hang, cot = vi_tri // 3, vi_tri % 3
        acts = []
        if hang > 0:
            acts.append('Up')
        if hang < 2:
            acts.append('Down')
        if cot > 0:
            acts.append('Left')
        if cot < 2:
            acts.append('Right')
        return acts

    def result(self, state, action):
        vi_tri = state.index(0)
        vi_tri_moi = vi_tri + MOVES_8P[action]
        ds = list(state)
        ds[vi_tri], ds[vi_tri_moi] = ds[vi_tri_moi], ds[vi_tri]
        return tuple(ds)

    def cost(self, state, action, next_state):
        if action == 'Up' or action == 'Down':
            return 1
        return 2

    def h(self, state):
        tong = 0
        for vi_tri in range(9):
            so = state[vi_tri]
            if so != 0:
                dich = so - 1
                tong += abs(vi_tri // 3 - dich // 3) * 1 + abs(vi_tri % 3 - dich % 3) * 2
        return tong

    def random_state(self):
        state = GOAL_8P
        for _ in range(30):
            state = self.result(state, random.choice(self.actions(state)))
        return state

    def value(self, state):
        dem = 0
        for i in range(9):
            if state[i] != 0 and state[i] == GOAL_8P[i]:
                dem += 1
        return dem


BEAM_K = 2

BEAM_CASES = {
    'Máy hút bụi 2 phòng A/B': [('A', 'C', 'D'), ('B', 'D', 'D')],
    '8 Puzzle': [(1, 2, 3, 4, 5, 6, 7, 0, 8), (1, 0, 3, 4, 2, 6, 7, 5, 8)],
}


def step(state, action):
    pos, a, b = state
    if action == 'Left':
        pos = 'A'
    elif action == 'Right':
        pos = 'B'
    elif pos == 'A':
        a = 'C'
    else:
        b = 'C'
    return (pos, a, b)


class BeliefVacuumProblem:
    def __init__(self, initial):
        self.initial = frozenset(initial)

    def is_goal(self, belief):
        return all(s[1] == 'C' and s[2] == 'C' for s in belief)

    def actions(self, belief):
        return ['Suck', 'Left', 'Right']

    def result(self, belief, action):
        return frozenset(step(s, action) for s in belief)


BELIEF_CASES = {
    'Partially observable (ADD, BDD, BCD, ADC)': [('A', 'D', 'D'), ('B', 'D', 'D'), ('B', 'C', 'D'), ('A', 'D', 'C')],
    'No observation (8 trạng thái)': [(p, a, b) for p in 'AB' for a in 'CD' for b in 'CD'],
}


class MapProblem:
    def __init__(self):
        self.variables = ['WA', 'NT', 'SA', 'Q', 'NSW', 'V', 'T']
        self.domains = {var: ['R', 'G', 'B'] for var in self.variables}
        self.neighbors = {
            'WA': ['NT', 'SA'],
            'NT': ['WA', 'SA', 'Q'],
            'SA': ['WA', 'NT', 'Q', 'NSW', 'V'],
            'Q': ['NT', 'SA', 'NSW'],
            'NSW': ['SA', 'Q', 'V'],
            'V': ['SA', 'NSW'],
            'T': []
        }

    def is_complete(self, assignment):
        return len(assignment) == len(self.variables)

    def is_consistent(self, var, value, assignment):
        for n in self.neighbors[var]:
            if n in assignment and assignment[n] == value:
                return False
        return True


class ABKProblem:
    def __init__(self):
        self.domains = {'A': [1, 2, 3], 'B': [1, 2, 3], 'K': [2, 3]}
        self.arcs = [('A', 'B'), ('B', 'A'), ('B', 'K'), ('K', 'B'), ('A', 'K'), ('K', 'A')]
        self.neighbors = {'A': ['B', 'K'], 'B': ['A', 'K'], 'K': ['B', 'A']}

    def is_consistent(self, xi, x, xj, y):
        if xi == 'A' and xj == 'B':
            return x < y
        if xi == 'B' and xj == 'A':
            return y < x
        if xi == 'B' and xj == 'K':
            return x < y
        if xi == 'K' and xj == 'B':
            return y < x
        return x != y


PROBLEMS = {
    'Máy hút bụi 2 phòng A/B': (VacuumProblem, VACUUM_CASES),
    '8 Puzzle': (EightPuzzleProblem, PUZZLE_CASES),
}
