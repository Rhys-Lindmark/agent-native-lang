#include <iostream>
#include <string>
#include <unordered_map>
#include <map>
#include <vector>
#include <cctype>
#include <algorithm>

using namespace std;

bool isNonZeroPositiveInteger(const string& s) {
    if (s.empty() || s.size() > 1 && s[0] == '0') return false;
    for (char c : s) {
        if (!isdigit(c)) return false;
    }
    return s[0] != '0' || s == "0";
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(nullptr);

    unordered_map<string, int> stock;
    unordered_map<string, int> reserved_orders; // order -> quantity
    unordered_map<string, int> order_quantities; // order -> quantity
    unordered_map<string, string> order_skus; // order -> sku

    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;

        vector<string> tokens;
        string token;
        for (char c : line) {
            if (isspace(c)) {
                if (!token.empty()) {
                    tokens.push_back(token);
                    token.clear();
                }
            } else {
                token += c;
            }
        }
        if (!token.empty()) tokens.push_back(token);

        if (tokens.empty()) continue;

        const string& cmd = tokens[0];

        if (cmd == "ADD") {
            if (tokens.size() != 3) {
                cout << "ERR bad command\n";
                continue;
            }
            const string& sku = tokens[1];
            const string& qty_str = tokens[2];
            if (!isNonZeroPositiveInteger(qty_str)) {
                cout << "ERR qty\n";
                continue;
            }
            int qty = stoi(qty_str);
            stock[sku] += qty;
            cout << "OK\n";
        } else if (cmd == "RESERVE") {
            if (tokens.size() != 4) {
                cout << "ERR bad command\n";
                continue;
            }
            const string& order = tokens[1];
            const string& sku = tokens[2];
            const string& qty_str = tokens[3];

            if (reserved_orders.find(order) != reserved_orders.end()) {
                cout << "ERR order exists\n";
                continue;
            }
            if (!isNonZeroPositiveInteger(qty_str)) {
                cout << "ERR qty\n";
                continue;
            }
            int qty = stoi(qty_str);
            if (stock.find(sku) == stock.end()) {
                cout << "ERR unknown sku\n";
                continue;
            }
            if (qty > stock[sku]) {
                cout << "ERR insufficient\n";
                continue;
            }

            reserved_orders[order] = qty;
            order_quantities[order] = qty;
            order_skus[order] = sku;
            stock[sku] -= qty;
            cout << "OK\n";
        } else if (cmd == "SHIP") {
            if (tokens.size() != 2) {
                cout << "ERR bad command\n";
                continue;
            }
            const string& order = tokens[1];
            if (reserved_orders.find(order) == reserved_orders.end()) {
                cout << "ERR unknown order\n";
                continue;
            }
            if (reserved_orders[order] == 0) {
                cout << "ERR not reserved\n";
                continue;
            }
            string sku = order_skus[order];
            int qty = order_quantities[order];
            reserved_orders.erase(order);
            cout << "OK\n";
        } else if (cmd == "CANCEL") {
            if (tokens.size() != 2) {
                cout << "ERR bad command\n";
                continue;
            }
            const string& order = tokens[1];
            if (reserved_orders.find(order) == reserved_orders.end()) {
                cout << "ERR unknown order\n";
                continue;
            }
            if (reserved_orders[order] == 0) {
                cout << "ERR not reserved\n";
                continue;
            }
            string sku = order_skus[order];
            int qty = order_quantities[order];
            stock[sku] += qty;
            reserved_orders.erase(order);
            cout << "OK\n";
        } else if (cmd == "STOCK") {
            if (tokens.size() != 2) {
                cout << "ERR bad command\n";
                continue;
            }
            const string& sku = tokens[1];
            if (stock.find(sku) == stock.end()) {
                cout << "ERR unknown sku\n";
                continue;
            }
            int available = stock[sku];
            int reserved = 0;
            for (const auto& [order, qty] : reserved_orders) {
                if (order_skus[order] == sku) {
                    reserved += qty;
                }
            }
            cout << available << " " << reserved << "\n";
        } else {
            cout << "ERR bad command\n";
        }
    }

    return 0;
}
