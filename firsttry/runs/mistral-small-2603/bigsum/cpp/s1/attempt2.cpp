#include <iostream>
#include <string>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    long long total = 0;
    long long current = 0;
    long long best = 0;

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        try {
            size_t pos;
            long long x = std::stoll(line, &pos);
            if (pos != line.size()) throw std::invalid_argument("extra characters");

            total += x;
            current += x;
            if (current > best) best = current;
            if (current < 0) current = 0;
        } catch (...) {
            std::cout << "ERR\n";
            return 0;
        }
    }

    std::cout << total << '\n';
    if (best >= 0) {
        std::cout << best << '\n';
    } else {
        std::cout << 0 << '\n';
    }
    return 0;
}
