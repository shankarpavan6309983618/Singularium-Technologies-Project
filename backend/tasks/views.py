import json
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from .scoring import calculate_task_score, detect_cycle
from datetime import date

@csrf_exempt
def analyze(request):
    if request.method != 'POST':
        return HttpResponseBadRequest('Only POST allowed')
    try:
        body = json.loads(request.body.decode('utf-8'))
    except Exception:
        return HttpResponseBadRequest('Invalid JSON')
    # expect a list of tasks
    tasks = body if isinstance(body, list) else body.get('tasks', [])
    # basic validation: ensure each task has an id (if not provided assign temporary)
    normalized = []
    for i, t in enumerate(tasks):
        nt = dict(t)
        if 'id' not in nt:
            nt['id'] = t.get('title','task') + '__' + str(i)
        if 'dependencies' not in nt or nt.get('dependencies') is None:
            nt['dependencies'] = []
        normalized.append(nt)

    # detect cycles
    has_cycle = detect_cycle(normalized)
    if has_cycle:
        # flag cycle and still attempt to score (but dependency bonuses ignored)
        result = {'error': 'circular_dependencies_detected'}
        return JsonResponse(result, status=400)

    enhanced = []
    for t in normalized:
        score, explanation = calculate_task_score(t, all_tasks=normalized)
        entry = dict(t)
        entry['score'] = score
        entry['explanation'] = explanation
        enhanced.append(entry)

    # sort descending by score
    enhanced.sort(key=lambda x: x['score'], reverse=True)
    return JsonResponse({'tasks': enhanced})

@csrf_exempt
def suggest(request):
    # For simplicity, accept optional POST with tasks list or default empty GET returns empty list
    try:
        if request.body:
            data = json.loads(request.body.decode('utf-8'))
            tasks = data if isinstance(data, list) else data.get('tasks', [])
        else:
            tasks = []
    except Exception:
        return HttpResponseBadRequest('Invalid JSON')

    normalized = []
    for i, t in enumerate(tasks):
        nt = dict(t)
        if 'id' not in nt:
            nt['id'] = t.get('title','task') + '__' + str(i)
        if 'dependencies' not in nt or nt.get('dependencies') is None:
            nt['dependencies'] = []
        normalized.append(nt)

    # score all
    scored = []
    for t in normalized:
        score, explanation = calculate_task_score(t, all_tasks=normalized)
        scored.append({'task': t, 'score': score, 'explanation': explanation})

    scored.sort(key=lambda x: x['score'], reverse=True)
    top3 = scored[:3]
    # Add human-readable reasons
    suggestions = []
    for item in top3:
        t = item['task']
        reason = []
        if item['explanation']['urgency'] >= 0.8:
            reason.append('Urgent / near due date or overdue')
        if item['explanation']['importance'] >= 0.7:
            reason.append('High importance')
        if item['explanation']['effort'] >= 0.7:
            reason.append('Quick win (low effort)')
        if item['explanation']['dependency'] > 0:
            reason.append('Blocks other tasks')
        suggestions.append({
            'task': t,
            'score': item['score'],
            'reasons': reason or ['Balanced priority']
        })
    return JsonResponse({'suggestions': suggestions})
