#include <iostream>
#include <string>
#include <sstream>
#include <vector>
#include <unordered_map>
#include <algorithm>

using namespace std;

// Helper to validate the quantity Q according to the strict rules:
// positive integer, no leading zero, no sign.
bool is_valid_qty(const string& s) {
    if (s.empty()) return false;
    if (s[0] == '0') return false; // No leading zero (includes '0' itself)
    if (s[0] == '+' || s[0] == '-') return false; // No signs
    for (char c : s) {
        if (!isdigit(c)) return false;
    }
    return true;
}

struct Order {
    string sku;
    long long qty;
};

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    unordered_map<string, long long> stock; // Total units in warehouse
    unordered_map<string, long long> reserved_sum; // Sum of units reserved for a specific SKU
    unordered_map<string, Order> orders; // Current active reservations
    unordered_map<string, bool> processed_orders; // Tracks if order ID was ever used

    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;
        
        stringstream ss(line);
        string cmd;
        if (!(ss >> cmd)) continue;

        vector<string> args;
        string arg;
        while (ss >> arg) args.push_back(arg);

        if (cmd == "ADD") {
            if (args.size() != 2) {
                cout << "ERR bad command\n";
            } else if (!is_valid_qty(args[1])) {
                cout << "ERR qty\n";
            } else {
                long long q = stoll(args[1]);
                stock[args[0]] += q;
                cout << "OK\n";
            }
        } else if (cmd == "RESERVE") {
            if (args.size() != 3) {
                cout << "ERR bad command\n";
            } else {
                string order_id = args[0];
                string sku = args[1];
                string q_str = args[2];

                if (processed_orders.count(order_id)) {
                    cout << "ERR order exists\n";
                } else if (!is_valid_qty(q_str)) {
                    cout << "ERR qty\n";
                } else if (stock.find(sku) == stock.end()) {
                    cout << "ERR unknown sku\n";
                } else {
                    long long q = stoll(q_str);
                    long long available = stock[sku] - reserved_sum[sku];
                    if (q > available) {
                        cout << "ERR insufficient\n";
                    } else {
                        orders[order_id] = {sku, q};
                        reserved_sum[sku] += q;
                        processed_orders[order_id] = true;
                        cout << "OK\n";
                    }
                }
            }
        } else if (cmd == "SHIP") {
            if (args.size() != 1) {
                cout << "ERR bad command\n";
            } else {
                string order_id = args[0];
                if (processed_orders.find(order_id) == processed_orders.end()) {
                    cout << "ERR unknown order\n";
                } else if (orders.find(order_id) == orders.end()) {
                    cout << "ERR not reserved\n";
                } else {
                    Order o = orders[order_id];
                    stock[o.sku] -= o.qty;
                    reserved_sum[o.sku] -= o.qty;
                    orders.erase(order_id);
                    cout << "OK\n";
                }
            }
        } else if (cmd == "CANCEL") {
            if (args.size() != 1) {
                cout << "ERR bad command\n";
            } else {
                string order_id = args[0];
                if (processed_orders.find(order_id) == processed_orders.end()) {
                    cout << "ERR unknown order\n";
                } else if (orders.find(order_id) == orders.end()) {
                    cout << "ERR not reserved\n";
                } else {
                    Order o = orders[order_id];
                    reserved_sum[o.sku] -= o.qty;
                    orders.erase(order_id);
                    cout << "OK\n";
                }
            }
        } else if (cmd == "STOCK") {
            if (args.size() != 1) {
                cout << "ERR bad command\n";
            } else {
                string sku = args[0];
                if (stock.find(sku) == stock.end()) {
                    cout << "ERR unknown sku\n";
                } else {
                    long long total = stock[sku];
                    long long res = reserved_sum[sku];
                    cout << (total - res) << " " << res << "\n";
                }
            }
        } else {
            cout << "ERR bad command\n";
        }
    }

    return 0;
}
