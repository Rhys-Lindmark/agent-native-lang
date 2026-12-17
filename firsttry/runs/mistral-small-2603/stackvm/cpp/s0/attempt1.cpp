#include <iostream>
#include <vector>
#include <string>
#include <unordered_map>
#include <cctype>
#include <sstream>
#include <algorithm>
#include <limits>

using namespace std;

struct Instruction {
    string op;
    vector<string> operands;
};

class StackMachine {
private:
    vector<long long> stack;
    vector<long long> call_stack;
    size_t pc = 0;
    size_t step_count = 0;
    bool halted = false;
    bool error_occurred = false;
    string error_msg;

    void push(long long value) {
        stack.push_back(value);
    }

    long long pop() {
        if (stack.empty()) {
            error_occurred = true;
            error_msg = "ERR stack underflow";
            return 0;
        }
        long long val = stack.back();
        stack.pop_back();
        return val;
    }

    void check_step_limit() {
        if (step_count >= 100000) {
            error_occurred = true;
            error_msg = "ERR step limit";
        }
        step_count++;
    }

public:
    unordered_map<string, size_t> labels;
    vector<Instruction> program;
    size_t start_pc = 0;

    bool validate_program() {
        // Check for duplicate labels
        unordered_map<string, size_t> label_positions;
        for (size_t i = 0; i < program.size(); ++i) {
            if (!program[i].op.empty() && program[i].op.back() == ':') {
                string label = program[i].op.substr(0, program[i].op.size() - 1);
                if (label_positions.find(label) != label_positions.end()) {
                    error_occurred = true;
                    error_msg = "ERR duplicate label";
                    return false;
                }
                label_positions[label] = i;
            }
        }
        labels = label_positions;

        // Check instructions
        for (size_t i = 0; i < program.size(); ++i) {
            const auto& instr = program[i];
            string op = instr.op;
            if (op.empty()) continue;

            if (op == "push") {
                if (instr.operands.size() != 1) {
                    error_occurred = true;
                    error_msg = "ERR bad instruction";
                    return false;
                }
                // Check if operand is a valid integer
                try {
                    stoll(instr.operands[0]);
                } catch (...) {
                    error_occurred = true;
                    error_msg = "ERR bad instruction";
                    return false;
                }
            } else if (op == "add" || op == "sub" || op == "mul" || op == "lt" || op == "eq") {
                if (instr.operands.size() != 0) {
                    error_occurred = true;
                    error_msg = "ERR bad instruction";
                    return false;
                }
            } else if (op == "div" || op == "mod") {
                if (instr.operands.size() != 0) {
                    error_occurred = true;
                    error_msg = "ERR bad instruction";
                    return false;
                }
            } else if (op == "dup" || op == "swap" || op == "over" || op == "drop" || op == "print") {
                if (instr.operands.size() != 0) {
                    error_occurred = true;
                    error_msg = "ERR bad instruction";
                    return false;
                }
            } else if (op == "jmp" || op == "jz" || op == "call") {
                if (instr.operands.size() != 1) {
                    error_occurred = true;
                    error_msg = "ERR bad instruction";
                    return false;
                }
                if (labels.find(instr.operands[0]) == labels.end()) {
                    error_occurred = true;
                    error_msg = "ERR unknown label";
                    return false;
                }
            } else if (op == "ret") {
                if (instr.operands.size() != 0) {
                    error_occurred = true;
                    error_msg = "ERR bad instruction";
                    return false;
                }
            } else if (op == "halt") {
                if (instr.operands.size() != 0) {
                    error_occurred = true;
                    error_msg = "ERR bad instruction";
                    return false;
                }
            } else if (op.back() == ':') {
                // Label definition - already processed
                continue;
            } else {
                error_occurred = true;
                error_msg = "ERR bad instruction";
                return false;
            }
        }

        return true;
    }

    void execute() {
        if (error_occurred) return;

        while (pc < program.size() && !halted && !error_occurred) {
            check_step_limit();
            if (error_occurred) break;

            const auto& instr = program[pc];
            string op = instr.op;
            if (op.empty()) {
                pc++;
                continue;
            }

            if (op.back() == ':') {
                pc++;
                continue;
            }

            if (op == "push") {
                long long val = stoll(instr.operands[0]);
                push(val);
                pc++;
            } else if (op == "add") {
                long long b = pop();
                long long a = pop();
                push(a + b);
                pc++;
            } else if (op == "sub") {
                long long b = pop();
                long long a = pop();
                push(a - b);
                pc++;
            } else if (op == "mul") {
                long long b = pop();
                long long a = pop();
                push(a * b);
                pc++;
            } else if (op == "div") {
                long long b = pop();
                long long a = pop();
                if (b == 0) {
                    error_occurred = true;
                    error_msg = "ERR division by zero";
                    break;
                }
                push(a / b);
                pc++;
            } else if (op == "mod") {
                long long b = pop();
                long long a = pop();
                if (b == 0) {
                    error_occurred = true;
                    error_msg = "ERR division by zero";
                    break;
                }
                push(a % b);
                pc++;
            } else if (op == "lt") {
                long long b = pop();
                long long a = pop();
                push(a < b ? 1 : 0);
                pc++;
            } else if (op == "eq") {
                long long b = pop();
                long long a = pop();
                push(a == b ? 1 : 0);
                pc++;
            } else if (op == "dup") {
                if (stack.empty()) {
                    error_occurred = true;
                    error_msg = "ERR stack underflow";
                    break;
                }
                push(stack.back());
                pc++;
            } else if (op == "swap") {
                if (stack.size() < 2) {
                    error_occurred = true;
                    error_msg = "ERR stack underflow";
                    break;
                }
                swap(stack[stack.size()-1], stack[stack.size()-2]);
                pc++;
            } else if (op == "over") {
                if (stack.size() < 2) {
                    error_occurred = true;
                    error_msg = "ERR stack underflow";
                    break;
                }
                push(stack[stack.size()-2]);
                pc++;
            } else if (op == "drop") {
                pop();
                pc++;
            } else if (op == "print") {
                cout << pop() << '\n';
                pc++;
            } else if (op == "jmp") {
                pc = labels[instr.operands[0]];
            } else if (op == "jz") {
                long long val = pop();
                if (val == 0) {
                    pc = labels[instr.operands[0]];
                } else {
                    pc++;
                }
            } else if (op == "call") {
                if (call_stack.size() >= 1000) {
                    error_occurred = true;
                    error_msg = "ERR call depth";
                    break;
                }
                call_stack.push_back(pc + 1);
                pc = labels[instr.operands[0]];
            } else if (op == "ret") {
                if (call_stack.empty()) {
                    error_occurred = true;
                    error_msg = "ERR return without call";
                    break;
                }
                pc = call_stack.back();
                call_stack.pop_back();
            } else if (op == "halt") {
                halted = true;
            }
        }
    }

    void print_output() {
        if (error_occurred) {
            cout << error_msg << endl;
        }
    }
};

string trim(const string& s) {
    auto start = s.begin();
    while (start != s.end() && isspace(*start)) {
        start++;
    }
    auto end = s.end();
    do {
        end--;
    } while (distance(start, end) > 0 && isspace(*end));
    return string(start, end + 1);
}

bool is_label(const string& s) {
    if (s.empty()) return false;
    if (!isalpha(s[0]) && s[0] != '_') return false;
    for (char c : s) {
        if (!isalnum(c) && c != '_') return false;
    }
    return true;
}

int main() {
    StackMachine sm;
    string line;
    bool first_instruction_found = false;

    while (getline(cin, line)) {
        // Strip comments
        size_t comment_pos = line.find('#');
        if (comment_pos != string::npos) {
            line = line.substr(0, comment_pos);
        }

        line = trim(line);
        if (line.empty()) continue;

        Instruction instr;
        if (line.back() == ':') {
            // Label definition
            string label = line.substr(0, line.size() - 1);
            if (!is_label(label)) {
                sm.error_occurred = true;
                sm.error_msg = "ERR bad instruction";
                break;
            }
            instr.op = label + ":";
        } else {
            istringstream iss(line);
            iss >> instr.op;
            string operand;
            while (iss >> operand) {
                instr.operands.push_back(operand);
            }
        }

        sm.program.push_back(instr);
        if (!first_instruction_found && instr.op != "" && instr.op.back() != ':') {
            first_instruction_found = true;
            sm.start_pc = sm.program.size() - 1;
        }
    }

    if (!sm.validate_program()) {
        sm.print_output();
        return 0;
    }

    sm.execute();
    sm.print_output();

    return 0;
}
