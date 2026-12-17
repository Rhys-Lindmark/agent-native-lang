#include <iostream>
#include <string>
#include <sstream>
#include <unordered_map>
#include <vector>

/**
 * Bank Ledger Simulation
 * Compiled with: g++ -std=c++20 -O2
 */

int main() {
    // Speed up I/O
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::unordered_map<std::string, long long> accounts;
    std::string line;

    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        std::stringstream ss(line);
        std::string cmd;
        if (!(ss >> cmd)) continue;

        if (cmd == "OPEN") {
            std::string name;
            if (!(ss >> name)) continue;
            if (accounts.contains(name)) {
                std::cout << "ERR exists\n";
            } else {
                accounts[name] = 0;
                std::cout << "OK\n";
            }
        } else if (cmd == "DEPOSIT") {
            std::string name;
            long long amt;
            if (!(ss >> name >> amt)) continue;
            if (!accounts.contains(name)) {
                std::cout << "ERR unknown\n";
            } else if (amt <= 0) {
                std::cout << "ERR amount\n";
            } else {
                accounts[name] += amt;
                std::cout << "OK\n";
            }
        } else if (cmd == "WITHDRAW") {
            std::string name;
            long long amt;
            if (!(ss >> name >> amt)) continue;
            if (!accounts.contains(name)) {
                std::cout << "ERR unknown\n";
            } else if (amt <= 0) {
                std::cout << "ERR amount\n";
            } else if (accounts[name] < amt) {
                std::cout << "ERR insufficient\n";
            } else {
                accounts[name] -= amt;
                std::cout << "OK\n";
            }
        } else if (cmd == "TRANSFER") {
            std::string from, to;
            long long amt;
            if (!(ss >> from >> to >> amt)) continue;
            if (!accounts.contains(from) || !accounts.contains(to)) {
                std::cout << "ERR unknown\n";
            } else if (from == to) {
                std::cout << "ERR self\n";
            } else if (amt <= 0) {
                std::cout << "ERR amount\n";
            } else if (accounts[from] < amt) {
                std::cout << "ERR insufficient\n";
            } else {
                accounts[from] -= amt;
                accounts[to] += amt;
                std::cout << "OK\n";
            }
        } else if (cmd == "BALANCE") {
            std::string name;
            if (!(ss >> name)) continue;
            if (!accounts.contains(name)) {
                std::cout << "ERR unknown\n";
            } else {
                std::cout << accounts[name] << "\n";
            }
        }
    }

    long long total = 0;
    for (auto const& [name, balance] : accounts) {
        total += balance;
    }
    std::cout << "TOTAL " << total << std::endl;

    return 0;
}
