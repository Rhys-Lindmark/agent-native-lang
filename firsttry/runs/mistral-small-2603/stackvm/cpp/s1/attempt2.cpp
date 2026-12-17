#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <unordered_map>
#include <charconv>
#include <cctype>
#include <algorithm>
#include <variant>
#include <stack>
#include <sstream>
#include <stdexcept>

using namespace std;

struct Instruction {
    string op;
    vector<string> args;
};

struct Label {
    size_t index;
};

using Program = vector<Instruction>;
using LabelMap = unordered_map<string, size_t>;

bool is_label_def(const string& line) {
    if (line.empty()) return false;
    size_t pos = line.find(':');
    if (pos == string::npos) return false;
    if (pos == 0) return false;
    for (size_t i = 0; i < pos; ++i) {
        char c = line[i];
        if (i == 0) {
            if (!(isalpha(c) || c == '_')) return false;
        } else {
            if (!(isalnum(c) || c == '_')) return false;
        }
    }
    return true;
}

string trim(const string& s) {
    size_t start = s.find_first_not_of(" \t");
    if (start == string::npos) return "";
    size_t end = s.find_last_not_of(" \t");
    return s.substr(start, end - start + 1);
}

vector<string> split(const string& s) {
    vector<string> tokens;
    string token;
    bool in_token = false;
    for (char c : s) {
        if (isspace(c)) {
            if (in_token) {
                tokens.push_back(token);
                token.clear();
                in_token = false;
            }
        } else {
            token += c;
            in_token = true;
        }
    }
    if (in_token) tokens.push_back(token);
    return tokens;
}

bool is_integer(const string& s) {
    if (s.empty()) return false;
    size_t start = 0;
    if (s[0] == '-') {
        if (s.size() == 1) return false;
        start = 1;
    }
    for (size_t i = start; i < s.size(); ++i) {
        if (!isdigit(s[i])) return false;
    }
    return true;
}

variant<Program, string> parse_program(istream& in) {
    Program program;
    LabelMap label_map;
    string line;
    size_t line_num = 0;

    while (getline(in, line)) {
        line_num++;
        line = trim(line);
        if (line.empty()) continue;
        if (line[0] == '#') continue;

        if (is_label_def(line)) {
            string label_name = line.substr(0, line.find(':'));
            if (label_map.find(label_name) != label_map.end()) {
                return "ERR duplicate label";
            }
            label_map[label_name] = program.size();
        } else {
            vector<string> tokens = split(line);
            if (tokens.empty()) continue;
            string op = tokens[0];
            vector<string> args(tokens.begin() + 1, tokens.end());
            program.push_back({op, args});
        }
    }

    // Validate instructions
    for (size_t i = 0; i < program.size(); ++i) {
        const auto& instr = program[i];
        const string& op = instr.op;
        const auto& args = instr.args;

        if (op == "push") {
            if (args.size() != 1) return "ERR bad instruction";
            if (!is_integer(args[0])) return "ERR bad instruction";
        } else if (op == "add" || op == "sub" || op == "mul" || op == "div" || op == "mod" ||
                   op == "lt" || op == "eq" || op == "dup" || op == "swap" || op == "over" ||
                   op == "drop" || op == "print" || op == "halt") {
            if (!args.empty()) return "ERR bad instruction";
        } else if (op == "jmp" || op == "jz" || op == "call") {
            if (args.size() != 1) return "ERR bad instruction";
            if (label_map.find(args[0]) == label_map.end()) return "ERR unknown label";
        } else if (op == "ret") {
            if (!args.empty()) return "ERR bad instruction";
        } else {
            return "ERR bad instruction";
        }
    }

    return program;
}

string run_program(const Program& program) {
    vector<int> stack;
    vector<size_t> call_stack;
    size_t ip = 0;
    size_t step_count = 0;
    stringstream output;

    while (ip < program.size()) {
        step_count++;
        if (step_count > 100000) {
            return output.str() + "ERR step limit";
        }

        const auto& instr = program[ip];
        const string& op = instr.op;
        const auto& args = instr.args;

        if (op == "push") {
            int value;
            from_chars(args[0].data(), args[0].data() + args[0].size(), value);
            stack.push_back(value);
        } else if (op == "add") {
            if (stack.size() < 2) return output.str() + "ERR stack underflow";
            int b = stack.back(); stack.pop_back();
            int a = stack.back(); stack.pop_back();
            stack.push_back(a + b);
        } else if (op == "sub") {
            if (stack.size() < 2) return output.str() + "ERR stack underflow";
            int b = stack.back(); stack.pop_back();
            int a = stack.back(); stack.pop_back();
            stack.push_back(a - b);
        } else if (op == "mul") {
            if (stack.size() < 2) return output.str() + "ERR stack underflow";
            int b = stack.back(); stack.pop_back();
            int a = stack.back(); stack.pop_back();
            stack.push_back(a * b);
        } else if (op == "div") {
            if (stack.size() < 2) return output.str() + "ERR stack underflow";
            int b = stack.back(); stack.pop_back();
            int a = stack.back(); stack.pop_back();
            if (b == 0) return output.str() + "ERR division by zero";
            stack.push_back(a / b);
        } else if (op == "mod") {
            if (stack.size() < 2) return output.str() + "ERR stack underflow";
            int b = stack.back(); stack.pop_back();
            int a = stack.back(); stack.pop_back();
            if (b == 0) return output.str() + "ERR division by zero";
            stack.push_back(a % b);
        } else if (op == "lt") {
            if (stack.size() < 2) return output.str() + "ERR stack underflow";
            int b = stack.back(); stack.pop_back();
            int a = stack.back(); stack.pop_back();
            stack.push_back(a < b ? 1 : 0);
        } else if (op == "eq") {
            if (stack.size() < 2) return output.str() + "ERR stack underflow";
            int b = stack.back(); stack.pop_back();
            int a = stack.back(); stack.pop_back();
            stack.push_back(a == b ? 1 : 0);
        } else if (op == "dup") {
            if (stack.empty()) return output.str() + "ERR stack underflow";
            stack.push_back(stack.back());
        } else if (op == "swap") {
            if (stack.size() < 2) return output.str() + "ERR stack underflow";
            swap(stack[stack.size()-1], stack[stack.size()-2]);
        } else if (op == "over") {
            if (stack.size() < 2) return output.str() + "ERR stack underflow";
            stack.push_back(stack[stack.size()-2]);
        } else if (op == "drop") {
            if (stack.empty()) return output.str() + "ERR stack underflow";
            stack.pop_back();
        } else if (op == "print") {
            if (stack.empty()) return output.str() + "ERR stack underflow";
            output << stack.back() << '\n';
            stack.pop_back();
        } else if (op == "jmp") {
            ip = stoul(args[0]);
            continue;
        } else if (op == "jz") {
            if (stack.empty()) return output.str() + "ERR stack underflow";
            int val = stack.back(); stack.pop_back();
            if (val == 0) {
                ip = stoul(args[0]);
                continue;
            }
        } else if (op == "call") {
            if (call_stack.size() >= 1000) return output.str() + "ERR call depth";
            call_stack.push_back(ip + 1);
            ip = stoul(args[0]);
            continue;
        } else if (op == "ret") {
            if (call_stack.empty()) return output.str() + "ERR return without call";
            ip = call_stack.back();
            call_stack.pop_back();
            continue;
        } else if (op == "halt") {
            break;
        }

        ip++;
    }

    if (!call_stack.empty()) {
        return output.str() + "ERR return without call";
    }

    return output.str();
}

int main() {
    auto parsed = parse_program(cin);
    if (holds_alternative<string>(parsed)) {
        cout << get<string>(parsed) << endl;
        return 0;
    }

    string result = run_program(get<Program>(parsed));
    if (!result.empty() && result.back() == '\n') {
        result.pop_back();
    }
    if (result.find("ERR") != string::npos) {
        cout << result << endl;
    } else {
        cout << result;
        if (!result.empty() && result.back() != '\n') {
            cout << endl;
        }
    }
    return 0;
}
