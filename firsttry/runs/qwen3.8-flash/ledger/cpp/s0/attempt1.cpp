#include <iostream>
#include <string>
#include <unordered_map>
#include <sstream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    unordered_map<string, long long> accounts; // name -> balance

    string line;
    while (getline(cin, line)) {
        // Ignore blank lines
        if (line.empty()) continue;

        istringstream iss(line);
        vector<string> tokens;
        string token;
        while (iss >> token) {
            tokens.push_back(token);
        }

        if (tokens.empty()) continue;

        string cmd = tokens[0];

        if (cmd == "OPEN") {
            if (tokens.size() < 2) {
                // Malformed command? The problem says names are non-empty tokens without spaces.
                // We assume well-formed input for the structure, but let's handle gracefully.
                // Actually, the spec doesn't mention malformed commands other than specific errors.
                // Let's assume at least OPEN has a name.
                cout << "ERR unknown\n";
                continue;
            }
            string name = tokens[1];
            if (accounts.find(name) != accounts.end()) {
                cout << "ERR exists\n";
            } else {
                accounts[name] = 0;
                cout << "OK\n";
            }
        } else if (cmd == "DEPOSIT") {
            if (tokens.size() < 3) {
                cout << "ERR unknown\n";
                continue;
            }
            string name = tokens[1];
            string amtStr = tokens[2];

            // Check existence first
            if (accounts.find(name) == accounts.end()) {
                cout << "ERR unknown\n";
                continue;
            }

            // Parse amount
            long long amt = 0;
            bool validAmt = true;
            try {
                size_t pos;
                amt = stoll(amtStr, &pos);
                if (pos != amtStr.length()) {
                    validAmt = false;
                }
            } catch (...) {
                validAmt = false;
            }

            if (!validAmt || amt <= 0) {
                cout << "ERR amount\n";
                continue;
            }

            accounts[name] += amt;
            cout << "OK\n";
        } else if (cmd == "WITHDRAW") {
            if (tokens.size() < 3) {
                cout << "ERR unknown\n";
                continue;
            }
            string name = tokens[1];
            string amtStr = tokens[2];

            // Check existence first
            if (accounts.find(name) == accounts.end()) {
                cout << "ERR unknown\n";
                continue;
            }

            // Parse amount
            long long amt = 0;
            bool validAmt = true;
            try {
                size_t pos;
                amt = stoll(amtStr, &pos);
                if (pos != amtStr.length()) {
                    validAmt = false;
                }
            } catch (...) {
                validAmt = false;
            }

            if (!validAmt || amt <= 0) {
                cout << "ERR amount\n";
                continue;
            }

            if (accounts[name] < amt) {
                cout << "ERR insufficient\n";
                continue;
            }

            accounts[name] -= amt;
            cout << "OK\n";
        } else if (cmd == "TRANSFER") {
            if (tokens.size() < 4) {
                cout << "ERR unknown\n";
                continue;
            }
            string from = tokens[1];
            string to = tokens[2];
            string amtStr = tokens[3];

            // Check existence of both accounts first
            bool fromExists = accounts.find(from) != accounts.end();
            bool toExists = accounts.find(to) != accounts.end();

            if (!fromExists || !toExists) {
                cout << "ERR unknown\n";
                continue;
            }

            // Check self transfer
            if (from == to) {
                cout << "ERR self\n";
                continue;
            }

            // Parse amount
            long long amt = 0;
            bool validAmt = true;
            try {
                size_t pos;
                amt = stoll(amtStr, &pos);
                if (pos != amtStr.length()) {
                    validAmt = false;
                }
            } catch (...) {
                validAmt = false;
            }

            if (!validAmt || amt <= 0) {
                cout << "ERR amount\n";
                continue;
            }

            if (accounts[from] < amt) {
                cout << "ERR insufficient\n";
                continue;
            }

            accounts[from] -= amt;
            accounts[to] += amt;
            cout << "OK\n";
        } else if (cmd == "BALANCE") {
            if (tokens.size() < 2) {
                cout << "ERR unknown\n";
                continue;
            }
            string name = tokens[1];
            if (accounts.find(name) == accounts.end()) {
                cout << "ERR unknown\n";
                continue;
            }
            cout << accounts[name] << "\n";
        } else {
            // Unknown command? Spec doesn't define behavior for unknown commands.
            // Assuming we just ignore or error. But based on typical problems, 
            // maybe it won't happen. Let's print nothing or an error? 
            // The spec lists specific commands. If an unrecognized command comes,
            // it's safer to do nothing or treat as error. Given the strict output format,
            // I'll assume only listed commands appear.
            // However, to be safe against crashes, let's just skip.
            // But wait, every command prints one result line. An unknown command isn't defined.
            // Let's assume input is well-formed with respect to command names.
        }
    }

    long long total = 0;
    for (const auto& pair : accounts) {
        total += pair.second;
    }
    cout << "TOTAL " << total << "\n";

    return 0;
}
