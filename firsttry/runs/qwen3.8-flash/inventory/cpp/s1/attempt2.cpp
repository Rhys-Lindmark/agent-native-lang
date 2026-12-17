#include <iostream>
#include <string>
#include <unordered_map>
#include <sstream>
#include <vector>

using namespace std;

struct OrderInfo {
    string sku;
    int qty;
    bool reserved; // true if currently reserved, false if shipped or cancelled
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    unordered_map<string, int> stock;       // total units added for each SKU
    unordered_map<string, int> reserved;    // units held by active reservations for each SKU
    unordered_map<string, OrderInfo> orders; // order id -> info

    string line;
    while (getline(cin, line)) {
        // Skip blank lines
        if (line.empty()) continue;

        istringstream iss(line);
        vector<string> tokens;
        string token;
        while (iss >> token) {
            tokens.push_back(token);
        }

        if (tokens.empty()) continue;

        const string& cmd = tokens[0];

        if (cmd == "ADD") {
            if (tokens.size() != 3) {
                cout << "ERR bad command\n";
                continue;
            }
            const string& sku = tokens[1];
            const string& qstr = tokens[2];

            // Validate Q: positive integer, no leading zero, no sign
            if (qstr.empty()) {
                cout << "ERR qty\n";
                continue;
            }
            bool valid = true;
            for (char c : qstr) {
                if (!isdigit(c)) {
                    valid = false;
                    break;
                }
            }
            if (!valid || qstr[0] == '0') {
                cout << "ERR qty\n";
                continue;
            }

            try {
                int q = stoi(qstr);
                if (q <= 0) {
                    cout << "ERR qty\n";
                    continue;
                }
                stock[sku] += q;
                // Ensure reserved map has an entry for this sku if not present
                if (reserved.find(sku) == reserved.end()) {
                    reserved[sku] = 0;
                }
                cout << "OK\n";
            } catch (...) {
                cout << "ERR qty\n";
            }
        } else if (cmd == "RESERVE") {
            if (tokens.size() != 4) {
                cout << "ERR bad command\n";
                continue;
            }
            const string& orderId = tokens[1];
            const string& sku = tokens[2];
            const string& qstr = tokens[3];

            // Check order exists
            if (orders.find(orderId) != orders.end()) {
                cout << "ERR order exists\n";
                continue;
            }

            // Validate Q
            if (qstr.empty()) {
                cout << "ERR qty\n";
                continue;
            }
            bool valid = true;
            for (char c : qstr) {
                if (!isdigit(c)) {
                    valid = false;
                    break;
                }
            }
            if (!valid || qstr[0] == '0') {
                cout << "ERR qty\n";
                continue;
            }

            int q;
            try {
                q = stoi(qstr);
                if (q <= 0) {
                    cout << "ERR qty\n";
                    continue;
                }
            } catch (...) {
                cout << "ERR qty\n";
                continue;
            }

            // Check unknown sku
            if (stock.find(sku) == stock.end()) {
                cout << "ERR unknown sku\n";
                continue;
            }

            // Check insufficient
            int available = stock[sku] - reserved[sku];
            if (q > available) {
                cout << "ERR insufficient\n";
                continue;
            }

            // All good
            orders[orderId] = {sku, q, true};
            reserved[sku] += q;
            cout << "OK\n";
        } else if (cmd == "SHIP") {
            if (tokens.size() != 2) {
                cout << "ERR bad command\n";
                continue;
            }
            const string& orderId = tokens[1];

            if (orders.find(orderId) == orders.end()) {
                cout << "ERR unknown order\n";
                continue;
            }
            OrderInfo& oi = orders[orderId];
            if (!oi.reserved) {
                cout << "ERR not reserved\n";
                continue;
            }

            // Ship: units leave stock. Reserved decreases, stock decreases.
            // Actually, shipping means the reserved units are removed from both stock and reserved.
            // So: stock[sku] -= qty, reserved[sku] -= qty
            stock[oi.sku] -= oi.qty;
            reserved[oi.sku] -= oi.qty;
            oi.reserved = false;
            cout << "OK\n";
        } else if (cmd == "CANCEL") {
            if (tokens.size() != 2) {
                cout << "ERR bad command\n";
                continue;
            }
            const string& orderId = tokens[1];

            if (orders.find(orderId) == orders.end()) {
                cout << "ERR unknown order\n";
                continue;
            }
            OrderInfo& oi = orders[orderId];
            if (!oi.reserved) {
                cout << "ERR not reserved\n";
                continue;
            }

            // Cancel: units become available again. Reserved decreases, stock stays same.
            reserved[oi.sku] -= oi.qty;
            oi.reserved = false;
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

            int avail = stock[sku] - reserved[sku];
            int res = reserved[sku];
            cout << avail << " " << res << "\n";
        } else {
            cout << "ERR bad command\n";
        }
    }

    return 0;
}
