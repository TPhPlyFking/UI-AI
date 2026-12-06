COST_SUCK = 1
COST_MOVE = 2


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


GOAL_8P = (1, 2, 3, 4, 5, 6, 7, 8, 0)
MOVES_8P = {'Up': -3, 'Down': 3, 'Left': -1, 'Right': 1}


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


VACUUM_CASES = {
    'A bẩn, B bẩn (A, D, D)': ('A', 'D', 'D'),
    'A bẩn, B sạch (A, D, C)': ('A', 'D', 'C'),
    'A sạch, B bẩn (A, C, D)': ('A', 'C', 'D'),
    'Máy ở B, cả hai bẩn (B, D, D)': ('B', 'D', 'D'),
    'Máy ở B, A bẩn (B, D, C)': ('B', 'D', 'C'),
    'Máy ở B, B bẩn (B, C, D)': ('B', 'C', 'D'),
}

PUZZLE_CASES = {
    'Mẫu của cô (123 406 758)': (1, 2, 3, 4, 0, 6, 7, 5, 8),
    'Một bước (123 450 786)': (1, 2, 3, 4, 5, 0, 7, 8, 6),
    'Ba bước (123 046 758)': (1, 2, 3, 0, 4, 6, 7, 5, 8),
    'Bốn bước (013 425 786)': (0, 1, 3, 4, 2, 5, 7, 8, 6),
    'Sáu bước (413 725 086)': (4, 1, 3, 7, 2, 5, 0, 8, 6),
    'Tám bước (136 452 780)': (1, 3, 6, 4, 5, 2, 7, 8, 0),
}

PROBLEMS = {
    'Máy hút bụi 2 phòng A/B': (VacuumProblem, VACUUM_CASES),
    '8 Puzzle': (EightPuzzleProblem, PUZZLE_CASES),
}
