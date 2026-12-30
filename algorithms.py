
import heapq
import math
import random
from collections import deque


class Node:
    def __init__(self, state, parent=None, action=None, g=0, depth=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.g = g
        self.depth = depth


def EXPAND(problem, node):
    s = node.state
    for a in problem.actions(s):
        s2 = problem.result(s, a)
        g = node.g + problem.cost(s, a, s2)
        yield Node(s2, node, a, g, node.depth + 1)


def SOLUTION(node):
    actions = []
    while node.parent is not None:
        actions.append(node.action)
        node = node.parent
    actions.reverse()
    return actions


def BFS(problem):
    node = Node(problem.initial)
    if problem.is_goal(node.state): return node
    frontier = deque([node])
    reached = {problem.initial}
    while frontier:
        node = frontier.popleft()
        for child in EXPAND(problem, node):
            s = child.state
            if problem.is_goal(s): return child
            if s not in reached:
                reached.add(s)
                frontier.append(child)
    return 'failure'


def DFS(problem):
    frontier = [Node(problem.initial)]
    reached = {problem.initial}
    while frontier:
        node = frontier.pop()
        if problem.is_goal(node.state): return node
        for child in EXPAND(problem, node):
            if child.state not in reached:
                reached.add(child.state)
                frontier.append(child)
    return 'failure'


def UCS(problem):
    node = Node(problem.initial, g=0)
    dem = 0
    frontier = [(node.g, dem, node)]
    reached = {problem.initial: node}
    while frontier:
        node = heapq.heappop(frontier)[2]
        if problem.is_goal(node.state): return node
        for child in EXPAND(problem, node):
            s = child.state
            if s not in reached or child.g < reached[s].g:
                reached[s] = child
                dem += 1
                heapq.heappush(frontier, (child.g, dem, child))
    return 'failure'


def DLS(problem, limit):
    return RECURSIVE_DLS(Node(problem.initial), problem, limit)


def RECURSIVE_DLS(node, problem, limit):
    if problem.is_goal(node.state): return node
    if limit == 0: return 'cutoff'
    cutoff_occurred = False
    for child in EXPAND(problem, node):
        result = RECURSIVE_DLS(child, problem, limit - 1)
        if result == 'cutoff': cutoff_occurred = True
        elif result != 'failure': return result
    if cutoff_occurred: return 'cutoff'
    return 'failure'


def IDS(problem):
    depth = 0
    while True:
        result = DLS(problem, depth)
        if result != 'cutoff': return result
        depth += 1


def BEST_FIRST_SEARCH(problem, f):
    node = Node(problem.initial, g=0)
    dem = 0
    frontier = [(f(node), dem, node)]
    reached = {problem.initial: node}
    while frontier:
        node = heapq.heappop(frontier)[2]
        if problem.is_goal(node.state): return node
        for child in EXPAND(problem, node):
            s = child.state
            if s not in reached or child.g < reached[s].g:
                reached[s] = child
                dem += 1
                heapq.heappush(frontier, (f(child), dem, child))
    return 'failure'


def GREEDY_BEST_FIRST(problem):
    return BEST_FIRST_SEARCH(problem, f=lambda n: problem.h(n.state))


def A_STAR(problem):
    return BEST_FIRST_SEARCH(problem, f=lambda n: n.g + problem.h(n.state))


def RBFS(problem):
    node = Node(problem.initial)
    node.f = problem.h(node.state)
    result, f = RBFS_REC(problem, node, float('inf'))
    return result


def RBFS_REC(problem, node, f_limit):
    if problem.is_goal(node.state): return node, node.f
    successors = list(EXPAND(problem, node))
    if not successors: return 'failure', float('inf')
    for s in successors:
        s.f = max(s.g + problem.h(s.state), node.f)
    while True:
        successors.sort(key=lambda n: n.f)
        best = successors[0]
        if best.f > f_limit: return 'failure', best.f
        if len(successors) > 1: alternative = successors[1].f
        else: alternative = float('inf')
        result, best.f = RBFS_REC(problem, best, min(f_limit, alternative))
        if result != 'failure': return result, best.f


def HILL_CLIMBING(problem, log=None):
    if log is None: log = []
    current = problem.initial
    while True:
        neighbors = []
        for a in problem.actions(current):
            s = problem.result(current, a)
            if s != current:
                neighbors.append((s, problem.value_hc(s)))
        neighbor = neighbors[0]
        for n in neighbors:
            if n[1] > neighbor[1]: neighbor = n
        if neighbor[1] <= problem.value_hc(current):
            log.append((current, neighbors, None))
            return current
        log.append((current, neighbors, neighbor[0]))
        current = neighbor[0]


def LOCAL_BEAM_SEARCH(problem, k, states=None, log=None):
    if log is None: log = []
    if states is None:
        states = [problem.random_state() for _ in range(k)]
    while True:
        for s in states:
            if problem.is_goal(s):
                log.append((states, [], [s]))
                return s
        successors = []
        for s in states:
            for a in problem.actions(s):
                s2 = problem.result(s, a)
                if s2 != s and s2 not in successors:
                    successors.append(s2)
        if not successors:
            log.append((states, [], []))
            return 'failure'
        successors.sort(key=lambda n: problem.value(n), reverse=True)
        best = successors[:k]
        log.append((states, [(s, problem.value(s)) for s in successors], best))
        states = best


def SIMULATED_ANNEALING(problem, T=3, T_min=0.1, log=None):
    if log is None: log = []
    current = problem.initial
    while T >= T_min:
        successors = []
        for a in problem.actions(current):
            s = problem.result(current, a)
            if s != current:
                successors.append(s)
        next = random.choice(successors)
        delta = problem.value(next) - problem.value(current)
        if delta > 0:
            log.append((T, current, next, delta, 1, None, True))
            current = next
        else:
            P = math.exp(delta / T)
            r = random.random()
            log.append((T, current, next, delta, P, r, r < P))
            if r < P:
                current = next
        T = T * 0.9
    return current


def AND_OR_GRAPH_SEARCH(problem):
    return OR_SEARCH(problem.initial, problem, [])


def OR_SEARCH(state, problem, path):
    if problem.is_goal(state):
        return []
    if state in path:
        return 'failure'
    for action in problem.actions(state):
        plan = AND_SEARCH(problem.results(state, action), problem, path + [state])
        if plan != 'failure':
            return [action, plan]
    return 'failure'


def AND_SEARCH(states, problem, path):
    conditional_plan = {}
    for s in states:
        plan = OR_SEARCH(s, problem, path)
        if plan == 'failure':
            return 'failure'
        conditional_plan[s] = plan
    return conditional_plan


def BELIEF_BFS(problem, log=None):
    if log is None: log = []
    if problem.is_goal(problem.initial):
        return []
    frontier = deque([problem.initial])
    path = {problem.initial: []}
    explored = set()
    log.append((None, list(frontier), list(explored), None))
    while frontier:
        node = frontier.popleft()
        explored.add(node)
        for action in problem.actions(node):
            child = problem.result(node, action)
            if child not in explored and child not in frontier:
                path[child] = path[node] + [action]
                if problem.is_goal(child):
                    log.append((node, list(frontier), list(explored), child))
                    return path[child]
                frontier.append(child)
        log.append((node, list(frontier), list(explored), None))
    return 'failure'


def SAO_CHEP(domains):
    return {var: list(domains[var]) for var in domains}


def BACKTRACKING_SEARCH(csp, log=None):
    if log is None: log = []
    log.append((None, None, 'bắt đầu', {}, SAO_CHEP(csp.domains)))
    return BACKTRACK({}, csp, log)


def SELECT_UNASSIGNED_VARIABLE(assignment, csp):
    for var in csp.variables:
        if var not in assignment:
            return var


def ORDER_DOMAIN_VALUES(var, assignment, csp):
    return csp.domains[var]


def BACKTRACK(assignment, csp, log):
    if csp.is_complete(assignment):
        return assignment
    var = SELECT_UNASSIGNED_VARIABLE(assignment, csp)
    for value in ORDER_DOMAIN_VALUES(var, assignment, csp):
        if csp.is_consistent(var, value, assignment):
            assignment[var] = value
            log.append((var, value, 'nhận', dict(assignment), SAO_CHEP(csp.domains)))
            result = BACKTRACK(assignment, csp, log)
            if result != 'failure':
                return result
            del assignment[var]
            log.append((var, value, 'quay lui', dict(assignment), SAO_CHEP(csp.domains)))
        else:
            log.append((var, value, 'vi phạm', dict(assignment), SAO_CHEP(csp.domains)))
    return 'failure'


def FC_SEARCH(csp, log=None):
    if log is None: log = []
    log.append((None, None, 'bắt đầu', {}, SAO_CHEP(csp.domains)))
    return FC_BACKTRACK({}, csp, log)


def INFERENCE(csp, var, value, assignment):
    inferences = []
    for n in csp.neighbors[var]:
        if n not in assignment and value in csp.domains[n]:
            if len(csp.domains[n]) == 1:
                return 'failure'
            inferences.append(n)
    return inferences


def FC_BACKTRACK(assignment, csp, log):
    if csp.is_complete(assignment):
        return assignment
    var = SELECT_UNASSIGNED_VARIABLE(assignment, csp)
    for value in ORDER_DOMAIN_VALUES(var, assignment, csp):
        if csp.is_consistent(var, value, assignment):
            assignment[var] = value
            ket_qua = 'miền rỗng'
            inferences = INFERENCE(csp, var, value, assignment)
            if inferences != 'failure':
                old = {n: list(csp.domains[n]) for n in inferences}
                for n in inferences:
                    csp.domains[n].remove(value)
                log.append((var, value, 'nhận', dict(assignment), SAO_CHEP(csp.domains)))
                result = FC_BACKTRACK(assignment, csp, log)
                if result != 'failure':
                    return result
                for n in inferences:
                    csp.domains[n] = old[n]
                ket_qua = 'quay lui'
            del assignment[var]
            log.append((var, value, ket_qua, dict(assignment), SAO_CHEP(csp.domains)))
        else:
            log.append((var, value, 'vi phạm', dict(assignment), SAO_CHEP(csp.domains)))
    return 'failure'


def AC_3(csp, log=None):
    if log is None: log = []
    queue = list(csp.arcs)
    log.append((None, [], SAO_CHEP(csp.domains), list(queue)))
    while queue:
        xi, xj = queue.pop(0)
        cu = list(csp.domains[xi])
        if RM_INCONSISTENT_VALUES(csp, xi, xj):
            for xk in csp.neighbors[xi]:
                if (xk, xi) not in queue:
                    queue.append((xk, xi))
        xoa = [x for x in cu if x not in csp.domains[xi]]
        log.append(((xi, xj), xoa, SAO_CHEP(csp.domains), list(queue)))
    return csp.domains


def RM_INCONSISTENT_VALUES(csp, xi, xj):
    removed = False
    for x in list(csp.domains[xi]):
        found = False
        for y in csp.domains[xj]:
            if csp.is_consistent(xi, x, xj, y):
                found = True
        if not found:
            csp.domains[xi].remove(x)
            removed = True
    return removed


UNINFORMED = {'BFS': BFS, 'DFS': DFS, 'UCS': UCS, 'DLS': DLS, 'IDS': IDS}
INFORMED = {'Greedy': GREEDY_BEST_FIRST, 'A*': A_STAR, 'RBFS': RBFS}
LOCAL = {'Hill-climbing': HILL_CLIMBING, 'Beam search': LOCAL_BEAM_SEARCH, 'Annealing': SIMULATED_ANNEALING}
COMPLEX = {'AND-OR': AND_OR_GRAPH_SEARCH, 'Belief state': BELIEF_BFS}
CSP = {'Backtracking': BACKTRACKING_SEARCH, 'Forward checking': FC_SEARCH, 'AC-3': AC_3}
