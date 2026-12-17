type Task = {
    name: string;
    priority: bigint;
    order: bigint;
};

class PriorityScheduler {
    private tasks: Task[] = [];
    private counter: bigint = 0n;

    private compareTasks(a: Task, b: Task): number {
        if (a.priority !== b.priority) {
            return a.priority > b.priority ? -1 : 1;
        }
        return a.order < b.order ? -1 : 1;
    }

    add(name: string, priority: bigint): string {
        if (this.tasks.some(t => t.name === name)) {
            return "ERR";
        }
        this.tasks.push({ name, priority, order: this.counter++ });
        return "OK";
    }

    run(): string {
        if (this.tasks.length === 0) {
            return "IDLE";
        }
        this.tasks.sort(this.compareTasks);
        return this.tasks.shift()!.name;
    }

    peek(): string {
        if (this.tasks.length === 0) {
            return "IDLE";
        }
        this.tasks.sort(this.compareTasks);
        return this.tasks[0].name;
    }

    boost(name: string, delta: bigint): string {
        const index = this.tasks.findIndex(t => t.name === name);
        if (index === -1) {
            return "ERR";
        }
        this.tasks[index].priority += delta;
        this.tasks[index].order = this.counter++;
        return "OK";
    }

    count(): string {
        return this.tasks.length.toString();
    }
}

function main() {
    const scheduler = new PriorityScheduler();
    const input = require('fs').readFileSync(0, 'utf-8');

    for (const line of input.split('\n')) {
        if (!line.trim()) continue;

        const [cmd, ...args] = line.split(' ');
        let result: string;

        switch (cmd) {
            case 'ADD': {
                const [name, priorityStr] = args;
                const priority = BigInt(priorityStr);
                result = scheduler.add(name, priority);
                break;
            }
            case 'RUN':
                result = scheduler.run();
                break;
            case 'PEEK':
                result = scheduler.peek();
                break;
            case 'BOOST': {
                const [name, deltaStr] = args;
                const delta = BigInt(deltaStr);
                result = scheduler.boost(name, delta);
                break;
            }
            case 'COUNT':
                result = scheduler.count();
                break;
            default:
                result = "ERR"; // should never happen as per problem statement
        }

        console.log(result);
    }
}

main();
