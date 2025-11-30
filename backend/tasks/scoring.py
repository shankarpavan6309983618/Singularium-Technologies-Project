from datetime import datetime, date, timedelta
from collections import deque

def parse_date(d):
    if not d:
        return None
    if isinstance(d, date):
        return d
    try:
        return datetime.strptime(d, '%Y-%m-%d').date()
    except Exception:
        return None

def detect_cycle(tasks):
    # tasks: list of dicts with 'id' and 'dependencies'
    graph = {}
    for t in tasks:
        graph[t.get('id')] = list(t.get('dependencies') or [])
    visited = set()
    rec = set()
    def dfs(u):
        if u in rec:
            return True
        if u in visited:
            return False
        visited.add(u); rec.add(u)
        for v in graph.get(u, []):
            if dfs(v):
                return True
        rec.remove(u)
        return False
    for node in graph:
        if dfs(node):
            return True
    return False

def calculate_task_score(task, all_tasks=None, weights=None):
    '''
    task: dict with keys title, due_date (YYYY-MM-DD), estimated_hours, importance (1-10), dependencies (list of ids), id
    all_tasks: list of all tasks (for dependency impact)
    weights: dict allowing customization of weights
    Returns (score, explanation)
    '''
    if weights is None:
        weights = {
            'urgency': 0.4,
            'importance': 0.35,
            'effort': 0.15,
            'dependency': 0.10
        }
    # normalize importance to 0-1
    importance = task.get('importance') or 5
    importance = max(1, min(10, importance))
    imp_score = (importance - 1) / 9.0

    # effort: lower hours -> higher quick-win score
    estimated = task.get('estimated_hours')
    try:
        estimated = float(estimated) if estimated is not None else 1.0
    except Exception:
        estimated = 1.0
    # map effort to 0-1, where <=1 hour => 1.0, >=8 hours => 0.0
    eff_score = max(0.0, min(1.0, (8.0 - estimated) / 7.0))

    # urgency: based on days until due
    due = parse_date(task.get('due_date'))
    today = date.today()
    if due is None:
        # no due date: low urgency
        urg_score = 0.2
    else:
        delta = (due - today).days
        if delta < 0:
            # overdue -> very high urgency; scale by how overdue
            urg_score = 1.0 + min(1.0, abs(delta)/30.0)
        elif delta <= 1:
            urg_score = 0.95
        elif delta <= 3:
            urg_score = 0.8
        elif delta <= 7:
            urg_score = 0.6
        elif delta <= 30:
            urg_score = 0.35
        else:
            urg_score = 0.1

    # dependency: tasks that block others should be higher
    dep_score = 0.0
    if all_tasks:
        # count how many tasks depend on this task id
        tid = task.get('id')
        if tid is not None:
            count = sum(1 for t in all_tasks if tid in (t.get('dependencies') or []))
            # normalize assuming 0-5 range
            dep_score = max(0.0, min(1.0, count / 5.0))

    # compute weighted sum
    score = (weights['urgency'] * urg_score +
             weights['importance'] * imp_score +
             weights['effort'] * eff_score +
             weights['dependency'] * dep_score)

    # scale to 0-100
    final = round(score * 100, 2)
    explanation = {
        'urgency': round(urg_score,3),
        'importance': round(imp_score,3),
        'effort': round(eff_score,3),
        'dependency': round(dep_score,3),
        'weights': weights
    }
    return final, explanation
