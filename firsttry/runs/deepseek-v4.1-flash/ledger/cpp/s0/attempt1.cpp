#include <iostream>
#include <string>
#include <unordered_map>
#include <sstream>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::unordered_map<std::string, long long> accounts;
    std::string line;

    while (std::getline(std::cin, line)) {
        // trim whitespace
        size_t start = line.find_first_not_of(" \t\r\n");
        if (start == std::string::npos) continue;
        size_t end = line.find_last_not_of(" \t\r\n");
        line = line.substr(start, end - start + 1);
        if (line.empty()) continue;

        std::istringstream iss(line);
        std::string cmd;
        iss >> cmd;

        if (cmd == "OPEN") {
            std::string name;
            iss >> name;
            if (accounts.count(name)) {
                std::cout << "ERR exists\n";
            } else {
                accounts[name] = 0;
                std::cout << "OK\n";
            }
        } else if (cmd == "DEPOSIT") {
            std::string name;
            long long amt;
            iss >> name >> amt;
            if (!accounts.count(name)) {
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
            iss >> name >> amt;
            if (!accounts.count(name)) {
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
            iss >> from >> to >> amt;
            if (!accounts.count(from) || !accounts.count(to)) {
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
            iss >> name;
            if (!accounts.count(name)) {
                std::cout << "ERR unknown\n";
            } else {
                std::cout << accounts[name] << "\n";
            }
        }
    }

    long long total = 0;
    for (auto& [k, v] : accounts) total += v;
    std::cout << "TOTAL " << total << "\n";

    return 0;
}
