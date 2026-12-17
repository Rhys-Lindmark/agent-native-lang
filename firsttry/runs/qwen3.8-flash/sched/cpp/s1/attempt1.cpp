#include <iostream>
#include <string>
#include <map>
#include <set>
#include <vector>

using namespace std;

struct Task {
    string name;
    long long priority;
    long long eligibility_time; // sequence number when it became eligible
};

struct CompareTask {
    bool operator()(const Task& a, const Task& b) const {
        if (a.priority != b.priority) {
            return a.priority > b.priority; // higher priority comes first in set? No, we want max heap behavior.
            // Actually, std::set is ordered by strict weak ordering.
            // We want the "best" task to be at begin() or rbegin()?
            // Let's define: lower value in comparator means earlier in iteration.
            // If we want highest priority first, and for equal priority earliest eligibility first:
            // Comparator returns true if a should come before b.
            // So if a has higher priority than b, a should come before b -> return true.
            // Wait, standard set uses less-than semantics. 
            // Let's stick to: 
            // Return true if a is "better" than b? No, that's not how set works directly for sorting order unless we reverse.
            // Let's define the order such that the "best" task is the smallest element according to the comparator.
            // Best = Highest Priority. If priorities differ, higher priority is better.
            // So if a.prio > b.prio, a is better. To make a smaller than b in set order:
            // return a.prio > b.prio;
            
            if (a.priority != b.priority) {
                return a.priority > b.priority;
            }
            // Equal priority: earlier eligibility time is better.
            // Lower time is better. To make it smaller in set order:
            // return a.time < b.time;
            return a.eligibility_time < b.eligibility_time;
        }
    }
};

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    map<string, Task> waiting_tasks;
    set<Task, CompareTask> priority_queue;
    
    long long global_sequence = 0;
    
    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;
        
        vector<string> tokens;
        size_t pos = 0;
        string token;
        char delimiter = ' ';
        
        // Simple tokenizer since spaces are single separators
        stringstream ss(line);
        string cmd;
        if (!(ss >> cmd)) continue;
        
        if (cmd == "ADD") {
            string name;
            long long p;
            if (ss >> name >> p) {
                if (waiting_tasks.find(name) != waiting_tasks.end()) {
                    cout << "ERR\n";
                } else {
                    Task t{name, p, global_sequence++};
                    waiting_tasks[name] = t;
                    priority_queue.insert(t);
                    cout << "OK\n";
                }
            }
        } else if (cmd == "RUN") {
            if (priority_queue.empty()) {
                cout << "IDLE\n";
            } else {
                auto it = priority_queue.begin();
                Task best = *it;
                priority_queue.erase(it);
                waiting_tasks.erase(best.name);
                cout << best.name << "\n";
            }
        } else if (cmd == "PEEK") {
            if (priority_queue.empty()) {
                cout << "IDLE\n";
            } else {
                auto it = priority_queue.begin();
                cout << it->name << "\n";
            }
        } else if (cmd == "BOOST") {
            string name;
            long long d;
            if (ss >> name >> d) {
                auto it_map = waiting_tasks.find(name);
                if (it_map == waiting_tasks.end()) {
                    cout << "ERR\n";
                } else {
                    Task old_task = it_map->second;
                    // Remove from PQ
                    priority_queue.erase(old_task);
                    
                    // Update
                    Task new_task = old_task;
                    new_task.priority += d;
                    new_task.eligibility_time = global_sequence++;
                    
                    // Insert back
                    priority_queue.insert(new_task);
                    waiting_tasks[name] = new_task;
                    
                    cout << "OK\n";
                }
            }
        } else if (cmd == "COUNT") {
            cout << waiting_tasks.size() << "\n";
        }
    }
    
    return 0;
}
