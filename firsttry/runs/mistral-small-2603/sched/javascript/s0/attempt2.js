const readline = require('readline');
const { stdin, stdout } = require('process');

const rl = readline.createInterface({
  input: stdin,
  output: stdout,
  terminal: false
});

class PriorityScheduler {
  constructor() {
    this.tasks = new Map(); // name -> { priority, order }
    this.orderCounter = 0;
    this.waiting = []; // array of { name, priority, order }
  }

  add(name, priority) {
    if (this.tasks.has(name)) {
      return 'ERR';
    }
    const order = this.orderCounter++;
    this.tasks.set(name, { priority, order });
    this.waiting.push({ name, priority, order });
    return 'OK';
  }

  run() {
    if (this.waiting.length === 0) {
      return 'IDLE';
    }

    // Find the task with the highest priority (and earliest order on ties)
    let maxIndex = 0;
    for (let i = 1; i < this.waiting.length; i++) {
      if (this.waiting[i].priority > this.waiting[maxIndex].priority ||
          (this.waiting[i].priority === this.waiting[maxIndex].priority &&
           this.waiting[i].order < this.waiting[maxIndex].order)) {
        maxIndex = i;
      }
    }

    const task = this.waiting[maxIndex];
    this.waiting.splice(maxIndex, 1);
    this.tasks.delete(task.name);
    return task.name;
  }

  peek() {
    if (this.waiting.length === 0) {
      return 'IDLE';
    }

    // Find the task with the highest priority (and earliest order on ties)
    let maxIndex = 0;
    for (let i = 1; i < this.waiting.length; i++) {
      if (this.waiting[i].priority > this.waiting[maxIndex].priority ||
          (this.waiting[i].priority === this.waiting[maxIndex].priority &&
           this.waiting[i].order < this.waiting[maxIndex].order)) {
        maxIndex = i;
      }
    }

    return this.waiting[maxIndex].name;
  }

  boost(name, delta) {
    const task = this.tasks.get(name);
    if (!task) {
      return 'ERR';
    }
    task.priority += delta;
    // Update the order to make it appear after all existing tasks
    task.order = this.orderCounter++;
    return 'OK';
  }

  count() {
    return this.waiting.length.toString();
  }
}

const scheduler = new PriorityScheduler();

rl.on('line', (line) => {
  if (line.trim() === '') return;

  const parts = line.split(' ');
  const command = parts[0];

  switch (command) {
    case 'ADD': {
      const name = parts[1];
      const priority = parseInt(parts[2], 10);
      console.log(scheduler.add(name, priority));
      break;
    }
    case 'RUN': {
      console.log(scheduler.run());
      break;
    }
    case 'PEEK': {
      console.log(scheduler.peek());
      break;
    }
    case 'BOOST': {
      const name = parts[1];
      const delta = parseInt(parts[2], 10);
      console.log(scheduler.boost(name, delta));
      break;
    }
    case 'COUNT': {
      console.log(scheduler.count());
      break;
    }
  }
});

rl.on('close', () => {
  process.exit(0);
});
