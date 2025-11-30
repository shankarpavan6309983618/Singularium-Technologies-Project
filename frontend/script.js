function getStrategyWeights(strategy){
    // maps UI strategy to weight overrides
    if(strategy === 'fast'){
        return {urgency:0.2, importance:0.2, effort:0.5, dependency:0.1};
    } else if(strategy === 'impact'){
        return {urgency:0.2, importance:0.6, effort:0.1, dependency:0.1};
    } else if(strategy === 'deadline'){
        return {urgency:0.7, importance:0.15, effort:0.1, dependency:0.05};
    }
    // smart balance
    return {urgency:0.4, importance:0.35, effort:0.15, dependency:0.1};
}

function renderTasks(tasks){
    const container = document.getElementById('results');
    container.innerHTML='';
    tasks.forEach(t=>{
        const card = document.createElement('div');
        card.className='card';
        const score = t.score || t.task && t.score || 0;
        let severity = 'low';
        if(score >= 75) severity='high';
        else if(score >= 40) severity='medium';
        card.classList.add(severity);
        card.innerHTML = '<strong>'+ (t.title || (t.task && t.task.title) || 'Untitled') + '</strong>' +
                         '<div>Score: '+ score +'</div>' +
                         '<div>Due: '+ (t.due_date || (t.task && t.task.due_date) || '—') +'</div>' +
                         '<div>Hours: '+ (t.estimated_hours || (t.task && t.task.estimated_hours) || '—') +'</div>' +
                         '<div>Importance: '+ (t.importance || (t.task && t.task.importance) || '—') +'</div>' +
                         '<div class="explain">Explanation: '+ JSON.stringify(t.explanation || t) +'</div>';
        container.appendChild(card);
    });
}

document.getElementById('analyzeBtn').addEventListener('click', async ()=>{
    const raw = document.getElementById('taskInput').value;
    let tasks = [];
    try{
        tasks = JSON.parse(raw);
        if(!Array.isArray(tasks)) throw 'Not an array';
    }catch(e){
        alert('Please provide a valid JSON array of tasks');
        return;
    }
    const strategy = document.getElementById('strategy').value;
    const weights = getStrategyWeights(strategy);
    try{
        const resp = await fetch('/api/tasks/analyze/', {
            method:'POST',
            headers:{'Content-Type':'application/json'},
            body: JSON.stringify(tasks)
        });
        if(!resp.ok){
            const err = await resp.json();
            alert('Error: '+ (err.error || 'Server error'));
            return;
        }
        const data = await resp.json();
        renderTasks(data.tasks);
    }catch(err){
        alert('Failed to call API. Make sure the Django server is running.');
        console.error(err);
    }
});

document.getElementById('suggestBtn').addEventListener('click', async ()=>{
    const raw = document.getElementById('taskInput').value;
    let tasks = [];
    try{
        tasks = JSON.parse(raw);
        if(!Array.isArray(tasks)) throw 'Not an array';
    }catch(e){
        alert('Please provide a valid JSON array of tasks');
        return;
    }
    try{
        const resp = await fetch('/api/tasks/suggest/', {
            method:'POST',
            headers:{'Content-Type':'application/json'},
            body: JSON.stringify(tasks)
        });
        if(!resp.ok){
            const err = await resp.json();
            alert('Error: '+ (err.error || 'Server error'));
            return;
        }
        const data = await resp.json();
        renderTasks(data.suggestions.map(s=> Object.assign({}, s.task, {score: s.score, explanation: s.reasons})));
    }catch(err){
        alert('Failed to call API. Make sure the Django server is running.');
        console.error(err);
    }
});
