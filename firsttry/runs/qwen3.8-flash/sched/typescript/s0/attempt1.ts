import * as readline from 'readline';

interface Task {
    name: string;
    priority: number;
    eligibilitySeq: number;
}

let tasks: Task[] = [];
let taskMap: Map<string, Task> = new Map();
let globalSeq: number = 0;

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

function findMaxTask(): Task | null {
    if (tasks.length === 0) return null;
    
    let maxIdx = 0;
    for (let i = 1; i < tasks.length; i++) {
        const current = tasks[i];
        const best = tasks[maxIdx];
        
        if (current.priority > best.priority) {
            maxIdx = i;
        } else if (current.priority === best.priority) {
            // Among equal priorities, the one that became eligible earliest wins.
            // "Earliest" means smaller eligibilitySeq.
            if (current.eligibilitySeq < best.eligibilitySeq) {
                maxIdx = i;
            }
        }
    }
    return tasks[maxIdx];
}

rl.on('line', (line: string) => {
    const trimmed = line.trim();
    if (trimmed.length === 0) return;

    const parts = trimmed.split(' ');
    const cmd = parts[0];

    if (cmd === 'ADD') {
        const name = parts[1];
        const pStr = parts[2];
        const p = parseInt(pStr, 10);

        if (taskMap.has(name)) {
            console.log('ERR');
        } else {
            const t: Task = {
                name: name,
                priority: p,
                eligibilitySeq: globalSeq++
            };
            tasks.push(t);
            taskMap.set(name, t);
            console.log('OK');
        }
    } else if (cmd === 'RUN') {
        const t = findMaxTask();
        if (t === null) {
            console.log('IDLE');
        } else {
            // Remove from array
            const idx = tasks.indexOf(t);
            tasks.splice(idx, 1);
            // Remove from map
            taskMap.delete(t.name);
            console.log(t.name);
        }
    } else if (cmd === 'PEEK') {
        const t = findMaxTask();
        if (t === null) {
            console.log('IDLE');
        } else {
            console.log(t.name);
        }
    } else if (cmd === 'BOOST') {
        const name = parts[1];
        const dStr = parts[2];
        const d = parseInt(dStr, 10);

        const t = taskMap.get(name);
        if (!t) {
            console.log('ERR');
        } else {
            t.priority += d;
            t.eligibilitySeq = globalSeq++;
            console.log('OK');
        }
    } else if (cmd === 'COUNT') {
        console.log(tasks.length.toString());
    }
});

rl.on('close', () => {
    process.exit(0);
});
