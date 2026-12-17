#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
#include <sstream>

struct Order {
    std::string sku;
    int qty;
    bool reserved; // true if currently reserved, false if shipped or cancelled
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    // stock[sku] = total units added (not including reservations logic directly)
    // Actually, let's track:
    // available = stock - reserved_held
    // We can store:
    //   total_stock[sku]: sum of all ADD quantities for this sku
    //   reserved_qty[sku]: sum of quantities held by active reservations
    
    // But we need to know which orders are active. Let's use:
    //   orders[order_id] -> Order struct with sku, qty, status
    //   For each sku, we maintain:
    //     total_added[sku]: total units ever added via ADD
    //     reserved_total[sku]: total units currently held by active reservations
    
    // Then available = total_added - reserved_total
    
    // When RESERVE: check order doesn't exist, qty valid, sku exists (total_added > 0? no, "never added" means not in map), Q <= available
    // When SHIP: decrement reserved_total for that sku, mark order as not reserved
    // When CANCEL: decrement reserved_total for that sku, mark order as not reserved
    // When STOCK: print available and reserved_total
    
    std::unordered_map<std::string, long long> total_added; // sku -> total units added
    std::unordered_map<std::string, long long> reserved_total; // sku -> total units in active reservations
    std::unordered_map<std::string, Order> orders; // order_id -> Order
    
    std::string line;
    while (std::getline(std::cin, line)) {
        // Skip blank lines
        if (line.empty()) continue;
        
        // Tokenize
        std::vector<std::string> tokens;
        std::istringstream iss(line);
        std::string token;
        while (iss >> token) {
            tokens.push_back(token);
        }
        
        if (tokens.empty()) continue; // shouldn't happen since we skipped empty, but just in case
        
        const std::string& cmd = tokens[0];
        
        if (cmd == "ADD") {
            if (tokens.size() != 3) {
                std::cout << "ERR bad command\n";
                continue;
            }
            const std::string& sku = tokens[1];
            const std::string& q_str = tokens[2];
            
            // Validate Q: positive integer, no leading zero, no sign
            bool valid_q = !q_str.empty();
            for (char c : q_str) {
                if (c < '0' || c > '9') {
                    valid_q = false;
                    break;
                }
            }
            if (!valid_q || q_str[0] == '0') {
                std::cout << "ERR qty\n";
                continue;
            }
            
            long long q = 0;
            try {
                q = std::stoll(q_str);
            } catch (...) {
                std::cout << "ERR qty\n";
                continue;
            }
            if (q <= 0) {
                std::cout << "ERR qty\n";
                continue;
            }
            
            total_added[sku] += q;
            // Initialize reserved_total if not present
            if (reserved_total.find(sku) == reserved_total.end()) {
                reserved_total[sku] = 0;
            }
            
            std::cout << "OK\n";
            
        } else if (cmd == "RESERVE") {
            if (tokens.size() != 4) {
                std::cout << "ERR bad command\n";
                continue;
            }
            const std::string& order_id = tokens[1];
            const std::string& sku = tokens[2];
            const std::string& q_str = tokens[3];
            
            // Check order exists first
            if (orders.find(order_id) != orders.end()) {
                std::cout << "ERR order exists\n";
                continue;
            }
            
            // Validate Q
            bool valid_q = !q_str.empty();
            for (char c : q_str) {
                if (c < '0' || c > '9') {
                    valid_q = false;
                    break;
                }
            }
            if (!valid_q || q_str[0] == '0') {
                std::cout << "ERR qty\n";
                continue;
            }
            
            long long q = 0;
            try {
                q = std::stoll(q_str);
            } catch (...) {
                std::cout << "ERR qty\n";
                continue;
            }
            if (q <= 0) {
                std::cout << "ERR qty\n";
                continue;
            }
            
            // Check SKU exists (was ever added)
            if (total_added.find(sku) == total_added.end()) {
                std::cout << "ERR unknown sku\n";
                continue;
            }
            
            long long available = total_added[sku] - reserved_total[sku];
            if (q > available) {
                std::cout << "ERR insufficient\n";
                continue;
            }
            
            // Create the order
            Order ord;
            ord.sku = sku;
            ord.qty = static_cast<int>(q); // Assuming q fits in int per problem constraints typically
            ord.reserved = true;
            orders[order_id] = ord;
            reserved_total[sku] += q;
            
            std::cout << "OK\n";
            
        } else if (cmd == "SHIP") {
            if (tokens.size() != 2) {
                std::cout << "ERR bad command\n";
                continue;
            }
            const std::string& order_id = tokens[1];
            
            auto it = orders.find(order_id);
            if (it == orders.end()) {
                std::cout << "ERR unknown order\n";
                continue;
            }
            
            Order& ord = it->second;
            if (!ord.reserved) {
                std::cout << "ERR not reserved\n";
                continue;
            }
            
            // Ship: units leave stock, reservation is consumed
            reserved_total[ord.sku] -= ord.qty;
            ord.reserved = false;
            
            std::cout << "OK\n";
            
        } else if (cmd == "CANCEL") {
            if (tokens.size() != 2) {
                std::cout << "ERR bad command\n";
                continue;
            }
            const std::string& order_id = tokens[1];
            
            auto it = orders.find(order_id);
            if (it == orders.end()) {
                std::cout << "ERR unknown order\n";
                continue;
            }
            
            Order& ord = it->second;
            if (!ord.reserved) {
                std::cout << "ERR not reserved\n";
                continue;
            }
            
            // Cancel: units become available again
            reserved_total[ord.sku] -= ord.qty;
            ord.reserved = false;
            
            std::cout << "OK\n";
            
        } else if (cmd == "STOCK") {
            if (tokens.size() != 2) {
                std::cout << "ERR bad command\n";
                continue;
            }
            const std::string& sku = tokens[1];
            
            if (total_added.find(sku) == total_added.end()) {
                std::cout << "ERR unknown sku\n";
                continue;
            }
            
            long long avail = total_added[sku] - reserved_total[sku];
            long long res = reserved_total[sku];
            
            std::cout << avail << " " << res << "\n";
            
        } else {
            std::cout << "ERR bad command\n";
        }
    }
    
    return 0;
}
