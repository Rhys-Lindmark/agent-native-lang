#include <iostream>
#include <string>
#include <unordered_map>
#include <sstream>
#include <vector>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    unordered_map<string, long long> accounts;
    string line;

    while (getline(cin, line)) {
        if (line.empty()) continue;

        stringstream ss(line);
        string cmd;
        if (!(ss >> cmd)) continue;

        if (cmd == "OPEN") {
            string name;
            if (!(ss >> name)) continue;
            if (accounts.count(name)) {
                cout << "ERR exists\n";
            } else {
                accounts[name] = 0;
                cout << "OK\n";
            }
        } else if (cmd == "DEPOSIT") {
            string name;
            long long amt;
            if (!(ss >> name >> amt)) continue;
            if (accounts.find(name) == accounts.end()) {
                cout << "ERR unknown\n";
            } else if (amt <= 0) {
                cout << "ERR amount\n";
            } else {
                accounts[name] += amt;
                cout << "OK\n";
            }
        } else if (cmd == "WITHDRAW") {
            string name;
            long long amt;
            if (!(ss >> name >> amt)) continue;
            if (accounts.find(name) == accounts.end()) {
                cout << "ERR unknown\n";
            } else if (amt <= 0) {
                cout << "ERR amount\n";
            } else if (accounts[name] < amt) {
                cout << "ERR insufficient\n";
            } else {
                accounts[name] -= amt;
                cout << "OK\n";
            }
        } else if (cmd == "TRANSFER") {
            string from, to;
            long long amt;
            if (!(ss >> from >> to >> amt)) continue;
            if (accounts.find(from) == accounts.end() || accounts.find(to) == accounts.end()) {
                cout << "ERR unknown\n";
            } else if (from == to) {
                cout << "ERR self\n";
            } else if (amt <= 0) {
                cout << "ERR amount\n";
            } else if (accounts[from] < amt) {
                cout << "ERR insufficient\n";
            } else {
                accounts[from] -= amt;
                accounts[to] += amt;
                cout << "OK\n";
            }
        } else if (cmd == "BALANCE") {
            string name;
            if (!(ss >> name)) continue;
            if (accounts.find(name) == accounts.end()) {
                cout << "ERR unknown\n";
            } else {
                cout << accounts[name] << "\n";
            }
        }
    }

    long long total = 0;
    for (auto const& [name, balance] : accounts) {
        total += balance;
    }
    cout << "TOTAL " << total << endl;

    return 0;
}

