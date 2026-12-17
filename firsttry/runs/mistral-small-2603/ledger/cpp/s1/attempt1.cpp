#include <iostream>
#include <string>
#include <unordered_map>
#include <sstream>
#include <cctype>

int main() {
    std::unordered_map<std::string, int> accounts;
    std::string line;

    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        std::istringstream iss(line);
        std::string cmd;
        iss >> cmd;

        if (cmd == "OPEN") {
            std::string name;
            iss >> name;
            if (accounts.find(name) != accounts.end()) {
                std::cout << "ERR exists\n";
            } else {
                accounts[name] = 0;
                std::cout << "OK\n";
            }
        } else if (cmd == "DEPOSIT") {
            std::string name;
            int amt;
            iss >> name >> amt;
            if (accounts.find(name) == accounts.end()) {
                std::cout << "ERR unknown\n";
            } else if (amt <= 0) {
                std::cout << "ERR amount\n";
            } else {
                accounts[name] += amt;
                std::cout << "OK\n";
            }
        } else if (cmd == "WITHDRAW") {
            std::string name;
            int amt;
            iss >> name >> amt;
            if (accounts.find(name) == accounts.end()) {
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
            int amt;
            iss >> from >> to >> amt;
            if (accounts.find(from) == accounts.end() || accounts.find(to) == accounts.end()) {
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
            if (accounts.find(name) == accounts.end()) {
                std::cout << "ERR unknown\n";
            } else {
                std::cout << accounts[name] << '\n';
            }
        }
    }

    int total = 0;
    for (const auto& [name, balance] : accounts) {
        total += balance;
    }
    std::cout << "TOTAL " << total << '\n';

    return 0;
}
