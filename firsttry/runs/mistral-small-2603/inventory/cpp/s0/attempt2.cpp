#include <iostream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <sstream>
#include <vector>
#include <cctype>
#include <algorithm>
#include <numeric>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    unordered_map<string, int> stock;
    unordered_map<string, pair<string, int>> reservations; // order -> (sku, quantity)
    unordered_set<string> used_orders;

    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;

        istringstream iss(line);
        vector<string> tokens;
        string token;
        while (iss >> token) {
            tokens.push_back(token);
        }

        if (tokens.empty()) {
            cout << "ERR bad command\n";
            continue;
        }

        const string& cmd = tokens[0];

        if (cmd == "ADD") {
            if (tokens.size() != 3) {
                cout << "ERR bad command\n";
                continue;
            }
            const string& sku = tokens[1];
            const string& qty_str = tokens[2];

            if (qty_str.empty() || qty_str.find_first_not_of("0123456789") != string::npos || (qty_str.size() > 1 && qty_str[0] == '0')) {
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

            if (used_orders.count(order)) {
                cout << "ERR order exists\n";
                continue;
            }
            if (qty_str.empty() || qty_str.find_first_not_of("0123456789") != string::npos || (qty_str.size() > 1 && qty_str[0] == '0')) {
                cout << "ERR qty\n";
                continue;
            }
            int qty = stoi(qty_str);
            if (!stock.count(sku)) {
                cout << "ERR unknown sku\n";
                continue;
            }

            int reserved_here = 0;
            for (const auto& [o, info] : reservations) {
                if (info.first == sku) reserved_here += info.second;
            }
            if (stock[sku] < reserved_here + qty) {
                cout << "ERR insufficient\n";
                continue;
            }

            reservations[order] = {sku, qty};
            used_orders.insert(order);
            cout << "OK\n";

        } else if (cmd == "SHIP") {
            if (tokens.size() != 2) {
                cout << "ERR bad command\n";
                continue;
            }
            const string& order = tokens[1];
            if (!used_orders.count(order)) {
                cout << "ERR unknown order\n";
                continue;
            }
            if (!reservations.count(order)) {
                cout << "ERR not reserved\n";
                continue;
            }

            const auto& [sku, qty] = reservations[order];
            stock[sku] -= qty;
            reservations.erase(order);
            cout << "OK\n";

        } else if (cmd == "CANCEL") {
            if (tokens.size() != 2) {
                cout << "ERR bad command\n";
                continue;
            }
            const string& order = tokens[1];
            if (!used_orders.count(order)) {
                cout << "ERR unknown order\n";
                continue;
            }
            if (!reservations.count(order)) {
                cout << "ERR not reserved\n";
                continue;
            }

            reservations.erase(order);
            cout << "OK\n";

        } else if (cmd == "STOCK") {
            if (tokens.size() != 2) {
                cout << "ERR bad command\n";
                continue;
            }
            const string& sku = tokens[1];
            if (!stock.count(sku)) {
                cout << "ERR unknown sku\n";
                continue;
            }

            int reserved = 0;
            for (const auto& [order, info] : reservations) {
                if (info.first == sku) reserved += info.second;
            }
            int available = stock[sku] - reserved;
            cout << available << " " << reserved << "\n";

        } else {
            cout << "ERR bad command\n";
        }
    }

    return 0;
}
