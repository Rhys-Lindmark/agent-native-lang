#include <iostream>
#include <string>
#include <sstream>
#include <unordered_map>
#include <vector>

struct Order {
    std::string sku;
    long long qty;
    int state; // 0 = reserved, 1 = shipped, 2 = cancelled
};

static bool parseQty(const std::string& s, long long& out) {
    if (s.empty()) return false;
    if (s[0] == '0' || s[0] == '+' || s[0] == '-') return false;
    long long v = 0;
    for (char c : s) {
        if (c < '0' || c > '9') return false;
        v = v * 10 + (c - '0');
        if (v > 1000000000000000000LL) return false;
    }
    out = v;
    return true;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::unordered_map<std::string, long long> stock;   // total units added
    std::unordered_map<std::string, long long> held;    // units held by reserved orders
    std::unordered_map<std::string, Order> orders;

    std::string line;
    while (std::getline(std::cin, line)) {
        // skip blank lines
        bool blank = true;
        for (char c : line) {
            if (!(c == ' ' || c == '\t' || c == '\r' || c == '\n')) { blank = false; break; }
        }
        if (blank) continue;

        std::istringstream iss(line);
        std::vector<std::string> tok;
        std::string t;
        while (iss >> t) tok.push_back(t);

        if (tok.empty()) continue;

        const std::string& cmd = tok[0];

        if (cmd == "ADD") {
            if (tok.size() != 3) { std::cout << "ERR bad command\n"; continue; }
            long long q;
            if (!parseQty(tok[2], q)) { std::cout << "ERR qty\n"; continue; }
            stock[tok[1]] += q;
            std::cout << "OK\n";
        } else if (cmd == "RESERVE") {
            if (tok.size() != 4) { std::cout << "ERR bad command\n"; continue; }
            const std::string& oid = tok[1];
            const std::string& sku = tok[2];
            if (orders.count(oid)) { std::cout << "ERR order exists\n"; continue; }
            long long q;
            if (!parseQty(tok[3], q)) { std::cout << "ERR qty\n"; continue; }
            auto it = stock.find(sku);
            if (it == stock.end()) { std::cout << "ERR unknown sku\n"; continue; }
            long long avail = it->second - held[sku];
            if (q > avail) { std::cout << "ERR insufficient\n"; continue; }
            held[sku] += q;
            orders[oid] = Order{sku, q, 0};
            std::cout << "OK\n";
        } else if (cmd == "SHIP") {
            if (tok.size() != 2) { std::cout << "ERR bad command\n"; continue; }
            auto it = orders.find(tok[1]);
            if (it == orders.end()) { std::cout << "ERR unknown order\n"; continue; }
            if (it->second.state != 0) { std::cout << "ERR not reserved\n"; continue; }
            it->second.state = 1;
            stock[it->second.sku] -= it->second.qty;
            held[it->second.sku] -= it->second.qty;
            std::cout << "OK\n";
        } else if (cmd == "CANCEL") {
            if (tok.size() != 2) { std::cout << "ERR bad command\n"; continue; }
            auto it = orders.find(tok[1]);
            if (it == orders.end()) { std::cout << "ERR unknown order\n"; continue; }
            if (it->second.state != 0) { std::cout << "ERR not reserved\n"; continue; }
            it->second.state = 2;
            held[it->second.sku] -= it->second.qty;
            std::cout << "OK\n";
        } else if (cmd == "STOCK") {
            if (tok.size() != 2) { std::cout << "ERR bad command\n"; continue; }
            auto it = stock.find(tok[1]);
            if (it == stock.end()) { std::cout << "ERR unknown sku\n"; continue; }
            long long h = held[tok[1]];
            std::cout << (it->second - h) << ' ' << h << '\n';
        } else {
            std::cout << "ERR bad command\n";
        }
    }
    return 0;
}
