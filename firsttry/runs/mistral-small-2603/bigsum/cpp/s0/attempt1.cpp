#include <iostream>
#include <string>

int main() {
    long long total = 0;
    long long max_prefix = 0;
    long long current_prefix = 0;

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        long long x;
        try {
            x = std::stoll(line);
        } catch (...) {
            // Ignore invalid lines (though problem says integers)
            continue;
        }

        total += x;
        current_prefix += x;
        if (current_prefix > max_prefix) {
            max_prefix = current_prefix;
        }
        if (current_prefix < 0) {
            current_prefix = 0;
        }
    }

    std::cout << total << '\n';
    std::cout << max_prefix << '\n';

    return 0;
}
