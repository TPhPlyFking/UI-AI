
import heapq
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


UNINFORMED = {'BFS': BFS, 'DFS': DFS, 'UCS': UCS, 'DLS': DLS, 'IDS': IDS}
INFORMED = {'Greedy': GREEDY_BEST_FIRST, 'A*': A_STAR, 'RBFS': RBFS}
