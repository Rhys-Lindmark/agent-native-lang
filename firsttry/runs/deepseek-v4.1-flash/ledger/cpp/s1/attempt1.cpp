#include <iostream>
#include <string>
#include <unordered_map>
#include <sstream>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::unordered_map<std::string, long long> accounts;
    long long total = 0;

    std::string line;
    while (std::getline(std::cin, line)) {
        // skip blank lines (only whitespace)
        bool blank = true;
        for (char c : line) {
            if (!std::isspace(static_cast<unsigned char>(c))) { blank = false; break; }
        }
        if (blank) continue;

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
                total += amt;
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
                total -= amt;
                std::cout << "OK\n";
            }
        } else if (cmd == "TRANSFER") {
            std::string from, to;
            long long amt;
            iss >> from >> to >> amt;
            bool fromExists = accounts.count(from) > 0;
            bool toExists = accounts.count(to) > 0;
            if (!fromExists || !toExists) {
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

    std::cout << "TOTAL " << total << "\n";
    return 0;
}
