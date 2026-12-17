#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>

using namespace std;

int main() {
    unordered_map<string, long long> accounts;
    vector<string> output;
    long long total = 0;

    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;

        size_t pos = 0;
        string cmd;
        while (pos < line.size() && line[pos] != ' ') pos++;
        cmd = line.substr(0, pos);

        if (cmd == "OPEN") {
            string name = line.substr(pos + 1);
            if (accounts.find(name) != accounts.end()) {
                output.push_back("ERR exists");
            } else {
                accounts[name] = 0;
                output.push_back("OK");
            }
        } else if (cmd == "DEPOSIT") {
            string rest = line.substr(pos + 1);
            size_t space_pos = rest.find(' ');
            string name = rest.substr(0, space_pos);
            string amt_str = rest.substr(space_pos + 1);
            if (accounts.find(name) == accounts.end()) {
                output.push_back("ERR unknown");
            } else {
                try {
                    long long amt = stoll(amt_str);
                    if (amt <= 0) {
                        output.push_back("ERR amount");
                    } else {
                        accounts[name] += amt;
                        total += amt;
                        output.push_back("OK");
                    }
                } catch (...) {
                    output.push_back("ERR amount");
                }
            }
        } else if (cmd == "WITHDRAW") {
            string rest = line.substr(pos + 1);
            size_t space_pos = rest.find(' ');
            string name = rest.substr(0, space_pos);
            string amt_str = rest.substr(space_pos + 1);
            if (accounts.find(name) == accounts.end()) {
                output.push_back("ERR unknown");
            } else {
                try {
                    long long amt = stoll(amt_str);
                    if (amt <= 0) {
                        output.push_back("ERR amount");
                    } else if (accounts[name] < amt) {
                        output.push_back("ERR insufficient");
                    } else {
                        accounts[name] -= amt;
                        total -= amt;
                        output.push_back("OK");
                    }
                } catch (...) {
                    output.push_back("ERR amount");
                }
            }
        } else if (cmd == "TRANSFER") {
            string rest = line.substr(pos + 1);
            size_t space_pos1 = rest.find(' ');
            string from = rest.substr(0, space_pos1);
            string rest2 = rest.substr(space_pos1 + 1);
            size_t space_pos2 = rest2.find(' ');
            string to = rest2.substr(0, space_pos2);
            string amt_str = rest2.substr(space_pos2 + 1);
            if (accounts.find(from) == accounts.end() || accounts.find(to) == accounts.end()) {
                output.push_back("ERR unknown");
            } else if (from == to) {
                output.push_back("ERR self");
            } else {
                try {
                    long long amt = stoll(amt_str);
                    if (amt <= 0) {
                        output.push_back("ERR amount");
                    } else if (accounts[from] < amt) {
                        output.push_back("ERR insufficient");
                    } else {
                        accounts[from] -= amt;
                        accounts[to] += amt;
                        output.push_back("OK");
                    }
                } catch (...) {
                    output.push_back("ERR amount");
                }
            }
        } else if (cmd == "BALANCE") {
            string name = line.substr(pos + 1);
            if (accounts.find(name) == accounts.end()) {
                output.push_back("ERR unknown");
            } else {
                output.push_back(to_string(accounts[name]));
            }
        } else {
            // Unknown command - treat as error? But task says commands are as specified.
            // Following the task description, this case shouldn't happen.
            // But to be safe, we'll output an error.
            output.push_back("ERR unknown");
        }
    }

    for (const auto& line : output) {
        cout << line << '\n';
    }
    cout << "TOTAL " << total << '\n';

    return 0;
}
