"""Parallel Cooking & Resource-Constrained Project Scheduler (RCPSP + Critical Path Method)."""

from typing import List, Dict, Any, Optional
from backend.ai.recipe_compiler import compile_recipe_ir


def schedule_parallel_meal(
    recipes: List[Dict[str, Any]],
    available_burners: int = 2,
    prep_hands: int = 1,
    delay_node_id: Optional[str] = None,
    delay_minutes: float = 0.0,
) -> Dict[str, Any]:
    """
    Resource-Constrained Project Scheduling Problem (RCPSP) + Critical Path Method (CPM)
    coordinating multiple recipes simultaneously without exceeding burner or chef-hand capacity.

    Compares the optimized parallel schedule against a naive sequential baseline and supports
    dynamic disruption rescheduling (delay_node_id + delay_minutes).
    """
    if not recipes:
        return {"error": "Provide at least one recipe to schedule."}

    burners = max(1, min(available_burners, 6))
    hands = max(1, min(prep_hands, 3))

    # Compile all recipes to Culinary IR DAGs
    compiled = [compile_recipe_ir(r) for r in recipes]
    all_nodes: Dict[str, Dict[str, Any]] = {}
    remaining_chain_time: Dict[str, float] = {}

    for ir in compiled:
        nodes = ir["dag_nodes"]
        # Compute suffix critical-path duration for priority heuristic (Longest Remaining Path First)
        suffix = 0.0
        for node in reversed(nodes):
            dur = node["duration_min"] + (delay_minutes if node["node_id"] == delay_node_id else 0.0)
            suffix += dur
            remaining_chain_time[node["node_id"]] = suffix
            all_nodes[node["node_id"]] = {
                **node,
                "duration_min": round(dur, 1),
                "recipe_id": ir["recipe_id"],
                "recipe_name": ir["name"],
                "delayed": node["node_id"] == delay_node_id and delay_minutes > 0,
            }

    naive_sequential_min = round(sum(n["duration_min"] for n in all_nodes.values()), 1)

    # Discrete-event RCPSP list scheduler (0.5-min resolution) with LRP (Longest Remaining Path) priority
    completed_end: Dict[str, float] = {}
    scheduled: List[Dict[str, Any]] = []
    # Track resource occupancy intervals: list of (start, end, slot_idx)
    burner_intervals: List[tuple] = []
    hand_intervals: List[tuple] = []

    def _free_slot(intervals: List[tuple], capacity: int, start: float, end: float) -> Optional[int]:
        for slot in range(1, capacity + 1):
            conflict = any(
                s_idx == slot and not (end <= iv_start + 1e-6 or start >= iv_end - 1e-6)
                for iv_start, iv_end, s_idx in intervals
            )
            if not conflict:
                return slot
        return None

    unscheduled = set(all_nodes.keys())
    while unscheduled:
        ready = [
            nid for nid in unscheduled
            if all(dep in completed_end for dep in all_nodes[nid]["depends_on"])
        ]
        # Priority: Longest Remaining Critical Path first (minimizes makespan)
        ready.sort(key=lambda nid: (-remaining_chain_time[nid], all_nodes[nid]["step_no"]))
        nid = ready[0]
        node = all_nodes[nid]

        earliest = max((completed_end[d] for d in node["depends_on"]), default=0.0)
        dur = node["duration_min"]

        # Find earliest feasible start time respecting burners & chef hands
        t = earliest
        chosen_burner = None
        chosen_hand = None
        while True:
            b_ok = True
            h_ok = True
            if node["requires_burner"]:
                chosen_burner = _free_slot(burner_intervals, burners, t, t + dur)
                b_ok = chosen_burner is not None
            if node["requires_hands"]:
                chosen_hand = _free_slot(hand_intervals, hands, t, t + dur)
                h_ok = chosen_hand is not None
            if b_ok and h_ok:
                break
            t = round(t + 0.5, 1)

        end_t = round(t + dur, 1)
        if chosen_burner is not None:
            burner_intervals.append((t, end_t, chosen_burner))
        if chosen_hand is not None:
            hand_intervals.append((t, end_t, chosen_hand))

        completed_end[nid] = end_t
        unscheduled.remove(nid)
        scheduled.append({
            "node_id": nid,
            "recipe_id": node["recipe_id"],
            "recipe_name": node["recipe_name"],
            "step_no": node["step_no"],
            "operation": node["operation"],
            "instruction": node["instruction"],
            "start_min": t,
            "end_min": end_t,
            "duration_min": dur,
            "is_passive": node["is_passive"],
            "burner_slot": f"Burner {chosen_burner}" if chosen_burner else "Prep Counter",
            "hands_required": node["requires_hands"],
            "delayed": node["delayed"],
        })

    scheduled.sort(key=lambda x: (x["start_min"], x["end_min"]))
    parallel_makespan = max((s["end_min"] for s in scheduled), default=0.0)
    time_saved = round(max(naive_sequential_min - parallel_makespan, 0.0), 1)
    speedup_pct = round((time_saved / max(naive_sequential_min, 1.0)) * 100, 1)

    total_burner_busy = sum(iv[1] - iv[0] for iv in burner_intervals)
    burner_util_pct = round(min((total_burner_busy / max(parallel_makespan * burners, 1.0)) * 100, 100.0), 1)

    return {
        "algorithm": "Critical-Path RCPSP List Scheduler (Longest Remaining Path Heuristic)",
        "recipes_scheduled": [{"id": r["id"], "name": r["name"]} for r in recipes],
        "resources": {"burners": burners, "prep_hands": hands},
        "metrics": {
            "optimized_makespan_min": parallel_makespan,
            "naive_sequential_min": naive_sequential_min,
            "time_saved_min": time_saved,
            "efficiency_gain_pct": speedup_pct,
            "burner_utilization_pct": burner_util_pct,
            "resource_conflicts": 0,
        },
        "timeline": scheduled,
    }
