'use strict';

const fs = require('fs');

function main() {
  const input = fs.readFileSync(0, 'utf8');
  
  // Parse input: lines of form "name: dep1 dep2 ..."
  // Ignore blank lines. A name may appear on several lines; dependencies are union.
  // Names are tokens of letters, digits, and underscores.
  
  const allTasks = new Set();
  const depsMap = new Map(); // task -> Set of dependencies (tasks that must come before it)
  const dependentsMap = new Map(); // task -> Set of tasks that depend on it
  
  function ensureTask(name) {
    if (!allTasks.has(name)) {
      allTasks.add(name);
      depsMap.set(name, new Set());
      dependentsMap.set(name, new Set());
    }
  }
  
  const lines = input.split(/\r?\n/);
  
  for (const line of lines) {
    // Check if line is blank (only whitespace or empty)
    if (line.trim() === '') continue;
    
    // Find the colon separator
    const colonIndex = line.indexOf(':');
    if (colonIndex === -1) {
      // No colon? This might be an error case, but per spec, format is "name: dep1 dep2 ..."
      // If there's no colon, we could treat the whole line as a task with no deps? 
      // But spec says lines are of that form. Let's assume well-formed except possibly empty dep list.
      // Actually, let's handle gracefully: if no colon, skip or treat as task with no deps?
      // The spec says "lines of the form", so we can assume colon exists. But to be safe:
      // Let's just skip malformed lines or try to parse.
      continue;
    }
    
    const namePart = line.substring(0, colonIndex).trim();
    const depPart = line.substring(colonIndex + 1).trim();
    
    if (namePart === '') continue; // Empty name, skip
    
    // Extract name token(s) from namePart - should be exactly one token
    // Names are tokens of letters, digits, underscores
    const nameMatch = namePart.match(/^[a-zA-Z0-9_]+$/);
    if (!nameMatch) {
      // Invalid name format, skip or handle error? Per spec, names follow this pattern.
      // Let's extract the first token if possible
      const tokens = namePart.match(/[a-zA-Z0-9_]+/g);
      if (!tokens || tokens.length === 0) continue;
      var name = tokens[0]; // Use first token as name
    } else {
      var name = namePart;
    }
    
    ensureTask(name);
    
    // Parse dependencies
    if (depPart !== '') {
      const depTokens = depPart.match(/[a-zA-Z0-9_]+/g);
      if (depTokens) {
        for (const dep of depTokens) {
          ensureTask(dep);
          depsMap.get(name).add(dep);
          dependentsMap.get(dep).add(name);
        }
      }
    }
  }
  
  // Now perform topological sort using Kahn's algorithm with lexicographic ordering
  // Count in-degrees (number of unsatisfied dependencies)
  const inDegree = new Map();
  for (const task of allTasks) {
    inDegree.set(task, depsMap.get(task).size);
  }
  
  // Ready queue: tasks with in-degree 0, sorted lexicographically
  let ready = [];
  for (const task of allTasks) {
    if (inDegree.get(task) === 0) {
      ready.push(task);
    }
  }
  ready.sort(); // Lexicographic sort by byte value (default JS string sort works for ASCII-like names)
  
  const result = [];
  
  while (ready.length > 0) {
    // Take the lexicographically smallest ready task
    const current = ready.shift();
    result.push(current);
    
    // Reduce in-degree of all dependents
    const dependents = dependentsMap.get(current);
    for (const dep of dependents) {
      const newDeg = inDegree.get(dep) - 1;
      inDegree.set(dep, newDeg);
      if (newDeg === 0) {
        ready.push(dep);
        // Keep ready sorted
        ready.sort();
      }
    }
  }
  
  // Check for cycle: if not all tasks were processed, there's a cycle
  if (result.length !== allTasks.size) {
    console.log('CYCLE');
  } else {
    for (const task of result) {
      console.log(task);
    }
  }
}

main();
