"""Classical AI Search: A* vs Dijkstra vs BFS vs Greedy Best-First + Held-Karp Exact TSP Store Router."""

import heapq
import time
from collections import deque
from typing import Dict, List, Tuple, Any

from backend.data.culinary_knowledge import STORE_GRID, STORE_SECTIONS

Pos = Tuple[int, int]


def _manhattan(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _neighbors(pos: Pos, grid: List[List[int]]) -> List[Pos]:
    rows, cols = len(grid), len(grid[0])
    r, c = pos
    res: List[Pos] = []
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
            res.append((nr, nc))
    return res


def _reconstruct(came_from: Dict[Pos, Pos], start: Pos, goal: Pos) -> List[Pos]:
    path = [goal]
    cur = goal
    while cur != start:
        cur = came_from[cur]
        path.append(cur)
    path.reverse()
    return path


def astar_search(start: Pos, goal: Pos, grid: List[List[int]] = STORE_GRID) -> Tuple[List[Pos], int]:
    """Optimal A* Search with admissible Manhattan distance heuristic."""
    pq: List[Tuple[int, int, Pos]] = [(0, 0, start)]
    came_from: Dict[Pos, Pos] = {}
    g_score: Dict[Pos, int] = {start: 0}
    expanded = 0

    while pq:
        _, g, cur = heapq.heappop(pq)
        if g > g_score.get(cur, 10**9):
            continue
        expanded += 1
        if cur == goal:
            return _reconstruct(came_from, start, goal), expanded
        for nxt in _neighbors(cur, grid):
            cand_g = g + 1
            if cand_g < g_score.get(nxt, 10**9):
                g_score[nxt] = cand_g
                came_from[nxt] = cur
                heapq.heappush(pq, (cand_g + _manhattan(nxt, goal), cand_g, nxt))
    return [start], expanded


def dijkstra_search(start: Pos, goal: Pos, grid: List[List[int]] = STORE_GRID) -> Tuple[List[Pos], int]:
    """Uniform-Cost / Dijkstra Search (h=0)."""
    pq: List[Tuple[int, Pos]] = [(0, start)]
    came_from: Dict[Pos, Pos] = {}
    dist: Dict[Pos, int] = {start: 0}
    expanded = 0
    while pq:
        g, cur = heapq.heappop(pq)
        if g > dist.get(cur, 10**9):
            continue
        expanded += 1
        if cur == goal:
            return _reconstruct(came_from, start, goal), expanded
        for nxt in _neighbors(cur, grid):
            cand = g + 1
            if cand < dist.get(nxt, 10**9):
                dist[nxt] = cand
                came_from[nxt] = cur
                heapq.heappush(pq, (cand, nxt))
    return [start], expanded


def bfs_search(start: Pos, goal: Pos, grid: List[List[int]] = STORE_GRID) -> Tuple[List[Pos], int]:
    """Uninformed Breadth-First Search (optimal on unit-cost grid)."""
    q = deque([start])
    came_from: Dict[Pos, Pos] = {}
    visited = {start}
    expanded = 0
    while q:
        cur = q.popleft()
        expanded += 1
        if cur == goal:
            return _reconstruct(came_from, start, goal), expanded
        for nxt in _neighbors(cur, grid):
            if nxt not in visited:
                visited.add(nxt)
                came_from[nxt] = cur
                q.append(nxt)
    return [start], expanded


def greedy_best_first_search(start: Pos, goal: Pos, grid: List[List[int]] = STORE_GRID) -> Tuple[List[Pos], int]:
    """Greedy Best-First Search (fast, not guaranteed optimal)."""
    pq: List[Tuple[int, Pos]] = [(_manhattan(start, goal), start)]
    came_from: Dict[Pos, Pos] = {}
    visited = {start}
    expanded = 0
    while pq:
        _, cur = heapq.heappop(pq)
        expanded += 1
        if cur == goal:
            return _reconstruct(came_from, start, goal), expanded
        for nxt in _neighbors(cur, grid):
            if nxt not in visited:
                visited.add(nxt)
                came_from[nxt] = cur
                heapq.heappush(pq, (_manhattan(nxt, goal), nxt))
    return [start], expanded


def _held_karp_exact_order(stops: List[str], start_name: str, end_name: str, grid: List[List[int]]) -> Tuple[List[str], int]:
    """
    Exact Held-Karp Dynamic Programming TSP solver (O(n^2 * 2^n)) for <= 10 intermediate stops.
    Guarantees globally shortest multi-stop walking distance from Entrance through all aisles to Checkout.
    """
    n = len(stops)
    if n <= 1:
        p, _ = astar_search(tuple(STORE_SECTIONS[start_name]["pos"]), tuple(STORE_SECTIONS[stops[0]]["pos"]), grid) if n == 1 else ([], 0)
        p2, _ = astar_search(tuple(STORE_SECTIONS[stops[0]]["pos"]), tuple(STORE_SECTIONS[end_name]["pos"]), grid) if n == 1 else ([], 0)
        return stops, max(len(p) - 1, 0) + max(len(p2) - 1, 0)

    nodes = [start_name] + stops + [end_name]
    dist_mat: Dict[Tuple[str, str], int] = {}
    for a in nodes:
        for b in nodes:
            if a == b:
                dist_mat[(a, b)] = 0
            else:
                path, _ = astar_search(tuple(STORE_SECTIONS[a]["pos"]), tuple(STORE_SECTIONS[b]["pos"]), grid)
                dist_mat[(a, b)] = max(len(path) - 1, 0)

    # dp[(mask, last_idx)] = (cost, prev_idx)
    dp: Dict[Tuple[int, int], Tuple[int, int]] = {}
    for i in range(n):
        dp[(1 << i, i)] = (dist_mat[(start_name, stops[i])], -1)

    for mask in range(1, 1 << n):
        for last in range(n):
            if not (mask & (1 << last)):
                continue
            if (mask, last) not in dp:
                continue
            cur_cost, _ = dp[(mask, last)]
            for nxt in range(n):
                if mask & (1 << nxt):
                    continue
                nmask = mask | (1 << nxt)
                ncost = cur_cost + dist_mat[(stops[last], stops[nxt])]
                if (nmask, nxt) not in dp or ncost < dp[(nmask, nxt)][0]:
                    dp[(nmask, nxt)] = (ncost, last)

    full_mask = (1 << n) - 1
    best_total = 10**9
    best_last = 0
    for last in range(n):
        total = dp[(full_mask, last)][0] + dist_mat[(stops[last], end_name)]
        if total < best_total:
            best_total = total
            best_last = last

    order_idx: List[int] = []
    mask = full_mask
    cur = best_last
    while cur != -1:
        order_idx.append(cur)
        _, prev = dp[(mask, cur)]
        mask ^= 1 << cur
        cur = prev
    order_idx.reverse()
    return [stops[i] for i in order_idx], best_total


def optimize_store_route(categories: List[str]) -> Dict[str, Any]:
    """
    Solves the globally optimal multi-stop grocery route using Held-Karp Exact TSP (for <=10 stops)
    and A* Search, benchmarking A* vs Dijkstra vs BFS vs Greedy Best-First Search.
    """
    t0 = time.perf_counter()
    valid_stops = []
    for cat in categories:
        if cat in STORE_SECTIONS and cat not in ("Entrance", "Checkout") and cat not in valid_stops:
            valid_stops.append(cat)

    if not valid_stops:
        valid_stops = ["Produce", "Dairy & Eggs", "Grains & Lentils"]

    if len(valid_stops) <= 9:
        ordered_stops, _ = _held_karp_exact_order(valid_stops, "Entrance", "Checkout", STORE_GRID)
        tsp_method = "Held-Karp Exact Dynamic Programming TSP (Globally Optimal)"
    else:
        # Nearest-Neighbor fallback for large stop counts
        remaining = list(valid_stops)
        ordered_stops = []
        cur_pos = tuple(STORE_SECTIONS["Entrance"]["pos"])
        while remaining:
            nxt = min(remaining, key=lambda s: _manhattan(cur_pos, tuple(STORE_SECTIONS[s]["pos"])))
            ordered_stops.append(nxt)
            remaining.remove(nxt)
            cur_pos = tuple(STORE_SECTIONS[nxt]["pos"])
        tsp_method = "Nearest-Neighbor Heuristic TSP"

    full_waypoints = ["Entrance"] + ordered_stops + ["Checkout"]

    astar_full_path: List[List[int]] = []
    astar_expanded = dijkstra_expanded = bfs_expanded = greedy_expanded = 0
    dijkstra_len = bfs_len = greedy_len = 0
    legs: List[Dict[str, Any]] = []

    for i in range(len(full_waypoints) - 1):
        src_name, dst_name = full_waypoints[i], full_waypoints[i + 1]
        s = tuple(STORE_SECTIONS[src_name]["pos"])
        g = tuple(STORE_SECTIONS[dst_name]["pos"])

        a_path, a_exp = astar_search(s, g)
        d_path, d_exp = dijkstra_search(s, g)
        b_path, b_exp = bfs_search(s, g)
        gr_path, gr_exp = greedy_best_first_search(s, g)

        astar_expanded += a_exp
        dijkstra_expanded += d_exp
        bfs_expanded += b_exp
        greedy_expanded += gr_exp
        dijkstra_len += max(len(d_path) - 1, 0)
        bfs_len += max(len(b_path) - 1, 0)
        greedy_len += max(len(gr_path) - 1, 0)

        seg = [[p[0], p[1]] for p in (a_path if i == 0 else a_path[1:])]
        astar_full_path.extend(seg)
        legs.append({
            "from": src_name,
            "to": dst_name,
            "aisle": STORE_SECTIONS[dst_name]["aisle"],
            "steps": max(len(a_path) - 1, 0),
            "astar_nodes_expanded": a_exp,
            "bfs_nodes_expanded": b_exp,
        })

    astar_len = max(len(astar_full_path) - 1, 0)
    efficiency_gain = round(((bfs_expanded - astar_expanded) / max(bfs_expanded, 1)) * 100, 1)
    solve_ms = round((time.perf_counter() - t0) * 1000, 2)

    return {
        "layout_note": "Simulated 10x12 supermarket floor plan for interactive route optimization & AI search benchmarking.",
        "tsp_solver": tsp_method,
        "solve_time_ms": solve_ms,
        "grid": STORE_GRID,
        "sections": STORE_SECTIONS,
        "ordered_waypoints": full_waypoints,
        "path": astar_full_path,
        "legs": legs,
        "benchmark": {
            "astar": {"path_steps": astar_len, "nodes_expanded": astar_expanded, "optimal": True},
            "dijkstra": {"path_steps": dijkstra_len, "nodes_expanded": dijkstra_expanded, "optimal": True},
            "bfs": {"path_steps": bfs_len, "nodes_expanded": bfs_expanded, "optimal": True},
            "greedy_best_first": {"path_steps": greedy_len, "nodes_expanded": greedy_expanded, "optimal": greedy_len == astar_len},
            "astar_vs_bfs_node_reduction_pct": efficiency_gain,
        },
        "estimated_walk_time_min": round(astar_len * 0.18 + len(ordered_stops) * 1.2, 1),
    }
