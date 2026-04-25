from __future__ import annotations

from collections import defaultdict


PRIORITY_WEIGHT = {
    "high_priority": 3,
    "normal_priority": 2,
    "low_priority": 1,
}


def summarize_queue(jobs: list[dict]) -> dict:
    by_priority = defaultdict(int)
    by_type = defaultdict(int)
    estimated_cost = 0.0

    for job in jobs:
        by_priority[job["priority"]] += 1
        by_type[job["type"]] += 1
        estimated_cost += job["estimated_cost"]

    next_job = sorted(jobs, key=lambda job: PRIORITY_WEIGHT.get(job["priority"], 0), reverse=True)[0]
    return {
        "queued_jobs": len(jobs),
        "by_priority": dict(by_priority),
        "by_type": dict(by_type),
        "estimated_total_cost": round(estimated_cost, 2),
        "next_job_to_process": next_job["job_id"],
    }
