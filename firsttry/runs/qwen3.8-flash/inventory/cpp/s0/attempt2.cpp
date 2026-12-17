#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
#include <sstream>
#include <cctype>

struct Order {
    std::string sku;
    long long qty;
    bool active;
};

// Helper to validate positive integer string
// Rules: non-empty, all digits, no leading zero unless value is 0? 
// Problem says: "Q must be a positive integer written without a leading zero or sign"
// So "0" is invalid (not positive). "01" is invalid (leading zero). "10" is valid.
bool isValidPositiveInt(const std::string& s, long long& val) {
    if (s.empty()) return false;
    
    // Check for any non-digit character first
    for (char c : s) {
        if (!std::isdigit(static_cast<unsigned char>(c))) {
            return false;
        }
    }
    
    // Check leading zero
    if (s[0] == '0') {
        return false; // Positive integers don't start with 0, and 0 itself is not positive
    }
    
    try {
        val = std::stoll(s);
    } catch (...) {
        return false;
    }
    
    if (val <= 0) return false;
    return true;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    // Maps to track stock levels
    // stock[sku] = total physical units currently in warehouse
    // reserved[sku] = total units currently held by active reservations
    std::unordered_map<std::string, long long> stock;
    std::unordered_map<std::string, long long> reserved;
    
    // Map to track orders
    std::unordered_map<std::string, Order> orders;

    std::string line;
    while (std::getline(std::cin, line)) {
        // Skip blank lines
        if (line.empty()) continue;

        std::vector<std::string> tokens;
        std::istringstream iss(line);
        std::string token;
        while (iss >> token) {
            tokens.push_back(token);
        }

        if (tokens.empty()) continue;

        const std::string& cmd = tokens[0];

        if (cmd == "ADD") {
            if (tokens.size() != 3) {
                std::cout << "ERR bad command\n";
                continue;
            }
            
            const std::string& sku = tokens[1];
            long long q;
            if (!isValidPositiveInt(tokens[2], q)) {
                std::cout << "ERR qty\n";
                continue;
            }

            // Initialize maps if new SKU
            if (stock.find(sku) == stock.end()) {
                stock[sku] = 0;
                reserved[sku] = 0;
            }

            stock[sku] += q;
            std::cout << "OK\n";

        } else if (cmd == "RESERVE") {
            if (tokens.size() != 4) {
                std::cout << "ERR bad command\n";
                continue;
            }

            const std::string& orderId = tokens[1];
            const std::string& sku = tokens[2];
            long long q;

            // 1. Check order exists
            if (orders.find(orderId) != orders.end()) {
                std::cout << "ERR order exists\n";
                continue;
            }

            // 2. Check qty validity
            if (!isValidPositiveInt(tokens[3], q)) {
                std::cout << "ERR qty\n";
                continue;
            }

            // 3. Check SKU known
            if (stock.find(sku) == stock.end()) {
                std::cout << "ERR unknown sku\n";
                continue;
            }

            // 4. Check sufficiency
            long long available = stock[sku] - reserved[sku];
            if (q > available) {
                std::cout << "ERR insufficient\n";
                continue;
            }

            // Success
            reserved[sku] += q;
            orders[orderId] = {sku, q, true};
            std::cout << "OK\n";

        } else if (cmd == "SHIP") {
            if (tokens.size() != 2) {
                std::cout << "ERR bad command\n";
                continue;
            }

            const std::string& orderId = tokens[1];

            auto it = orders.find(orderId);
            if (it == orders.end()) {
                std::cout << "ERR unknown order\n";
                continue;
            }

            Order& ord = it->second;
            if (!ord.active) {
                std::cout << "ERR not reserved\n";
                continue;
            }

            // Ship: units leave stock
            reserved[ord.sku] -= ord.qty;
            stock[ord.sku] -= ord.qty;
            ord.active = false;
            
            std::cout << "OK\n";

        } else if (cmd == "CANCEL") {
            if (tokens.size() != 2) {
                std::cout << "ERR bad command\n";
                continue;
            }

            const std::string& orderId = tokens[1];

            auto it = orders.find(orderId);
            if (it == orders.end()) {
                std::cout << "ERR unknown order\n";
                continue;
            }

            Order& ord = it->second;
            if (!ord.active) {
                std::cout << "ERR not reserved\n";
                continue;
            }

            // Cancel: units become available again (stock stays same, reserved decreases)
            reserved[ord.sku] -= ord.qty;
            ord.active = false;

            std::cout << "OK\n";

        } else if (cmd == "STOCK") {
            if (tokens.size() != 2) {
                std::cout << "ERR bad command\n";
                continue;
            }

            const std::string& sku = tokens[1];

            if (stock.find(sku) == stock.end()) {
                std::cout << "ERR unknown sku\n";
                continue;
            }

            long long avail = stock[sku] - reserved[sku];
            long long res = reserved[sku];
            
            std::cout << avail << " " << res << "\n";

        } else {
            std::cout << "ERR bad command\n";
        }
    }

    return 0;
}
