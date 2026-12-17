const fs = require('fs');

function main() {
    const input = fs.readFileSync('/dev/stdin', 'utf8');
    const lines = input.split('\n');
    
    // Map from name to task object: { name, priority, eligibilityTime }
    const tasks = new Map();
    let timeCounter = 0;
    
    const outputLines = [];
    
    for (const line of lines) {
        if (line.trim() === '') continue;
        
        const tokens = line.split(' ');
        const command = tokens[0];
        
        switch (command) {
            case 'ADD': {
                const name = tokens[1];
                const p = parseInt(tokens[2], 10);
                
                if (tasks.has(name)) {
                    outputLines.push('ERR');
                } else {
                    tasks.set(name, {
                        name: name,
                        priority: p,
                        eligibilityTime: timeCounter++
                    });
                    outputLines.push('OK');
                }
                break;
            }
            
            case 'RUN': {
                if (tasks.size === 0) {
                    outputLines.push('IDLE');
                } else {
                    // Find the task with highest priority, then earliest eligibilityTime
                    let bestTask = null;
                    for (const task of tasks.values()) {
                        if (bestTask === null || 
                            task.priority > bestTask.priority ||
                            (task.priority === bestTask.priority && task.eligibilityTime < bestTask.eligibilityTime)) {
                            bestTask = task;
                        }
                    }
                    
                    outputLines.push(bestTask.name);
                    tasks.delete(bestTask.name);
                }
                break;
            }
            
            case 'PEEK': {
                if (tasks.size === 0) {
                    outputLines.push('IDLE');
                } else {
                    let bestTask = null;
                    for (const task of tasks.values()) {
                        if (bestTask === null || 
                            task.priority > bestTask.priority ||
                            (task.priority === bestTask.priority && task.eligibilityTime < bestTask.eligibilityTime)) {
                            bestTask = task;
                        }
                    }
                    outputLines.push(bestTask.name);
                }
                break;
            }
            
            case 'BOOST': {
                const name = tokens[1];
                const d = parseInt(tokens[2], 10);
                
                if (!tasks.has(name)) {
                    outputLines.push('ERR');
                } else {
                    const task = tasks.get(name);
                    task.priority += d;
                    task.eligibilityTime = timeCounter++;
                    outputLines.push('OK');
                }
                break;
            }
            
            case 'COUNT': {
                outputLines.push(tasks.size.toString());
                break;
            }
        }
    }
    
    console.log(outputLines.join('\n'));
}

main();
