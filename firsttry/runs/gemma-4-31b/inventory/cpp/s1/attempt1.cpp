#include <iostream>
#include <string>
#include <sstream>
#include <vector>
#include <unordered_map>
#include <algorithm>

using namespace std;

struct Order {
    string sku;
    long long qty;
    bool active = false;
};

struct SkuData {
    long long total_stock = 0;
    long long reserved_stock = 0;
};

bool is_valid_qty(const string& s) {
    if (s.empty()) return false;
    if (s[0] == '0' || s[0] == '+' || s[0] == '-') return false;
    for (char c : s) if (!isdigit(c)) return false;
    return true;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    unordered_map<string, SkuData> inventory;
    unordered_map<string, Order> orders;

    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;
        
        stringstream ss(line);
        vector<string> tokens;
        string token;
        while (ss >> token) tokens.push_back(token);
        
        if (tokens.empty()) continue;

        const string& cmd = tokens[0];

        if (cmd == "ADD") {
            if (tokens.size() != 3) {
                cout << "ERR bad command\n";
            } else if (!is_valid_qty(tokens[2])) {
                cout << "ERR qty\n";
            } else {
                long long q = stoll(tokens[2]);
                inventory[tokens[1]].total_stock += q;
                cout << "OK\n";
            }
        } else if (cmd == "RESERVE") {
            if (tokens.size() != 4) {
                cout << "ERR bad command\n";
            } else if (orders.count(tokens[1])) {
                cout << "ERR order exists\n";
            } else if (!is_valid_qty(tokens[3])) {
                cout << "ERR qty\n";
            } else if (!inventory.count(tokens[2])) {
                cout << "ERR unknown sku\n";
            } else {
                long long q = stoll(tokens[3]);
                SkuData& data = inventory[tokens[2]];
                if (data.total_stock - data.reserved_stock < q) {
                    cout << "ERR insufficient\n";
                } else {
                    data.reserved_stock += q;
                    orders[tokens[1]] = {tokens[2], q, true};
                    cout << "OK\n";
                }
            }
        } else if (cmd == "SHIP") {
            if (tokens.size() != 2) {
                cout << "ERR bad command\n";
            } else if (!orders.count(tokens[1])) {
                cout << "ERR unknown order\n";
            } else if (!orders[tokens[1]].active) {
                cout << "ERR not reserved\n";
            } else {
                Order& o = orders[tokens[1]];
                inventory[o.sku].total_stock -= o.qty;
                inventory[o.sku].reserved_stock -= o.qty;
                o.active = false;
                cout << "OK\n";
            }
        } else if (cmd == "CANCEL") {
            if (tokens.size() != 2) {
                cout << "ERR bad command\n";
            } else if (!orders.count(tokens[1])) {
                cout << "ERR unknown order\n";
            } else if (!orders[tokens[1]].active) {
                cout << "ERR not reserved\n";
            } else {
                Order& o = orders[tokens[1]];
                inventory[o.sku].reserved_stock -= o.qty;
                o.active = false;
                cout << "OK\n";
            }
        } else if (cmd == "STOCK") {
            if (tokens.size() != 2) {
                cout << "ERR bad command\n";
            } else if (!inventory.count(tokens[1])) {
                cout << "ERR unknown sku\n";
            } else {
                SkuData& data = inventory[tokens[1]];
                cout << (data.total_stock - data.reserved_stock) << " " << data.reserved_stock << "\n";
            }
        } else {
            cout << "ERR bad command\n";
        }
    }

    return 0;
}

