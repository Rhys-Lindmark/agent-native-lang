#include <iostream>
#include <string>
#include <unordered_map>
#include <sstream>
#include <vector>

using namespace std;

bool validQty(const string& s) {
    if (s.empty()) return false;
    if (s[0] == '0') return false;
    for (char c : s) {
        if (c < '0' || c > '9') return false;
    }
    return true;
}

struct Order {
    string sku;
    long long qty;
    bool reserved; // true if currently reserved, false if shipped/cancelled
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    unordered_map<string, long long> stock;      // total units added
    unordered_map<string, long long> held;       // units held by reserved orders
    unordered_map<string, Order> orders;         // order id -> order info

    string line;
    while (getline(cin, line)) {
        // skip blank lines (only whitespace)
        bool blank = true;
        for (char c : line) {
            if (!isspace((unsigned char)c)) { blank = false; break; }
        }
        if (blank) continue;

        istringstream iss(line);
        vector<string> tok;
        string t;
        while (iss >> t) tok.push_back(t);

        if (tok.empty()) continue;

        const string& cmd = tok[0];

        if (cmd == "ADD") {
            if (tok.size() != 3) { cout << "ERR bad command\n"; continue; }
            const string& sku = tok[1];
            const string& qs = tok[2];
            if (!validQty(qs)) { cout << "ERR qty\n"; continue; }
            long long q = stoll(qs);
            stock[sku] += q;
            // ensure held entry exists
            if (held.find(sku) == held.end()) held[sku] = 0;
            cout << "OK\n";
        } else if (cmd == "RESERVE") {
            if (tok.size() != 4) { cout << "ERR bad command\n"; continue; }
            const string& oid = tok[1];
            const string& sku = tok[2];
            const string& qs = tok[3];
            if (orders.find(oid) != orders.end()) { cout << "ERR order exists\n"; continue; }
            if (!validQty(qs)) { cout << "ERR qty\n"; continue; }
            long long q = stoll(qs);
            auto it = stock.find(sku);
            if (it == stock.end()) { cout << "ERR unknown sku\n"; continue; }
            long long avail = it->second - held[sku];
            if (q > avail) { cout << "ERR insufficient\n"; continue; }
            held[sku] += q;
            orders[oid] = Order{sku, q, true};
            cout << "OK\n";
        } else if (cmd == "SHIP") {
            if (tok.size() != 2) { cout << "ERR bad command\n"; continue; }
            const string& oid = tok[1];
            auto it = orders.find(oid);
            if (it == orders.end()) { cout << "ERR unknown order\n"; continue; }
            if (!it->second.reserved) { cout << "ERR not reserved\n"; continue; }
            Order& o = it->second;
            stock[o.sku] -= o.qty;
            held[o.sku] -= o.qty;
            o.reserved = false;
            cout << "OK\n";
        } else if (cmd == "CANCEL") {
            if (tok.size() != 2) { cout << "ERR bad command\n"; continue; }
            const string& oid = tok[1];
            auto it = orders.find(oid);
            if (it == orders.end()) { cout << "ERR unknown order\n"; continue; }
            if (!it->second.reserved) { cout << "ERR not reserved\n"; continue; }
            Order& o = it->second;
            held[o.sku] -= o.qty;
            o.reserved = false;
            cout << "OK\n";
        } else if (cmd == "STOCK") {
            if (tok.size() != 2) { cout << "ERR bad command\n"; continue; }
            const string& sku = tok[1];
            auto it = stock.find(sku);
            if (it == stock.end()) { cout << "ERR unknown sku\n"; continue; }
            long long h = held.count(sku) ? held[sku] : 0;
            cout << (it->second - h) << " " << h << "\n";
        } else {
            cout << "ERR bad command\n";
        }
    }
    return 0;
}
