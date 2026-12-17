#include <iostream>
#include <string>
#include <map>
#include <set>
#include <vector>
#include <sstream>

using namespace std;

struct Task {
    string name;
    long long priority;
    long long eligibility_time; // sequence number when it became eligible
};

struct CompareTask {
    bool operator()(const Task& a, const Task& b) const {
        if (a.priority != b.priority) {
            return a.priority > b.priority; 
        }
        return a.eligibility_time < b.eligibility_time;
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
