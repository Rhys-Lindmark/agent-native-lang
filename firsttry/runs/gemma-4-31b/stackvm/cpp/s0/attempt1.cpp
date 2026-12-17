#include <iostream>
#include <string>
#include <vector>
#include <sstream>
#include <map>
#include <algorithm>

using namespace std;

typedef __int128_t int128;

int128 stringTo128(string s) {
    int128 res = 0;
    int sign = 1;
    int i = 0;
    if (s[0] == '-') { sign = -1; i = 1; }
    for (; i < s.length(); ++i) res = res * 10 + (s[i] - '0');
    return res * sign;
}

string int128ToString(int128 n) {
    if (n == 0) return "0";
    if (n < 0) return "-" + int128ToString(-n);
    string s = "";
    while (n > 0) {
        s += (char)('0' + (n % 10));
        n /= 10;
    }
    reverse(s.begin(), s.end());
    return s;
}

struct Instruction {
    string op;
    string arg;
    int index;
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string line;
    vector<Instruction> program;
    map<string, int> labels;
    vector<string> label_names;

    while (getline(cin, line)) {
        size_t hash_pos = line.find('#');
        if (hash_pos != string::npos) line = line.substr(0, hash_pos);
        
        size_t first = line.find_first_not_of(" \t\r\n");
        if (first == string::npos) continue;
        size_t last = line.find_last_not_of(" \t\r\n");
        line = line.substr(first, last - first + 1);

        if (line.back() == ':') {
            string name = line.substr(0, line.size() - 1);
            if (labels.count(name)) {
                cout << "ERR duplicate label" << endl;
                return 0;
            }
            labels[name] = (int)program.size();
            label_names.push_back(name);
        } else {
            stringstream ss(line);
            string op, arg;
            ss >> op >> arg;
            program.push_back({op, arg, (int)program.size()});
        }
    }

    for (auto& inst : program) {
        bool valid = false;
        if (inst.op == "push") {
            if (inst.arg.empty()) valid = false;
            else {
                if (inst.arg[0] == '-'') {
                    if (inst.arg.size() == 1 || !isdigit(inst.arg[1])) valid = false;
                    else valid = true;
                } else if (isdigit(inst.arg[0])) valid = true;
            }
        } else if (inst.op == "add" || inst.op == "sub" || inst.op == "mul" || 
                   inst.op == "div" || inst.op == "mod" || inst.op == "lt" || 
                   inst.op == "eq" || inst.op == "dup" || inst.op == "swap" || 
                   inst.op == "over" || inst.op == "drop" || inst.op == "print" || 
                   inst.op == "ret" || inst.op == "halt") {
            if (inst.arg.empty()) valid = true;
            else valid = false;
        } else if (inst.op == "jmp" || inst.op == "jz" || inst.op == "call") {
            if (!inst.arg.empty()) valid = true;
            else valid = false;
        }

        if (!valid) {
            cout << "ERR bad instruction" << endl;
            return 0;
        }
    }

    for (auto& inst : program) {
        if (inst.op == "jmp" || inst.op == "jz" || inst.op == "call") {
            if (labels.find(inst.arg) == labels.end()) {
                cout << "ERR unknown label" << endl;
                return 0;
            }
        }
    }

    vector<int128> stack;
    vector<int> call_stack;
    int pc = 0;
    int steps = 0;

    while (pc < program.size()) {
        if (steps >= 100000) {
            cout << "ERR step limit" << endl;
            return 0;
        }
        steps++;
        Instruction& inst = program[pc];

        if (inst.op == "push") {
            stack.push_back(stringTo128(inst.arg));
        } else if (inst.op == "add" || inst.op == "sub" || inst.op == "mul" || 
                   inst.op == "div" || inst.op == "mod" || inst.op == "lt" || inst.op == "eq") {
            if (stack.size() < 2) { cout << "ERR stack underflow" << endl; return 0; }
            int128 b = stack.back(); stack.pop_back();
            int128 a = stack.back(); stack.pop_back();
            if (inst.op == "add") stack.push_back(a + b);
            else if (inst.op == "sub") stack.push_back(a - b);
            else if (inst.op == "mul") stack.push_back(a * b);
            else if (inst.op == "div") {
                if (b == 0) { cout << "ERR division by zero" << endl; return 0; }
                stack.push_back(a / b);
            } else if (inst.op == "mod") {
                if (b == 0) { cout << "ERR division by zero" << endl; return 0; }
                stack.push_back(a % b);
            } else if (inst.op == "lt") stack.push_back(a < b);
            else if (inst.op == "eq") stack.push_back(a == b);
        } else if (inst.op == "dup") {
            if (stack.empty()) { cout << "ERR stack underflow" << endl; return 0; }
            stack.push_back(stack.back());
        } else if (inst.op == "swap") {
            if (stack.size() < 2) { cout << "ERR stack underflow" << endl; return 0; }
            swap(stack[stack.size()-1], stack[stack.size()-2]);
        } else if (inst.op == "over") {
            if (stack.size() < 2) { cout << "ERR stack underflow" << endl; return 0; }
            stack.push_back(stack[stack.size()-2]);
        } else if (inst.op == "drop") {
            if (stack.empty()) { cout << "ERR stack underflow" << endl; return 0; }
            stack.pop_back();
        } else if (inst.op == "print") {
            if (stack.empty()) { cout << "ERR stack underflow" << endl; return 0; }
            cout << int128ToString(stack.back()) << "\n";
            stack.pop_back();
        } else if (inst.op == "jmp") {
            pc = labels[inst.arg];
            continue;
        } else if (inst.op == "jz") {
            if (stack.empty()) { cout << "ERR stack underflow" << endl; return 0; }
            int128 val = stack.back(); stack.pop_back();
            if (val == 0) { pc = labels[inst.arg]; continue; }
        } else if (inst.op == "call") {
            if (call_stack.size() >= 1000) { cout << "ERR call depth" << endl; return 0; }
            call_stack.push_back(pc + 1);
            pc = labels[inst.arg];
            continue;
        } else if (inst.op == "ret") {
            if (call_stack.empty()) { cout << "ERR return without call" << endl; return 0; }
            pc = call_stack.back();
            call_stack.pop_back();
            continue;
        } else if (inst.op == "halt") {
            break;
        }
        pc++;
    }

    return 0;
}

