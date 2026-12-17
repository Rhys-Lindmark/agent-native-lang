#include <iostream>
#include <string>
#include <cctype>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        // Line must start with command letter, then a space.
        if (line.size() < 2 || line[1] != ' ') {
            // Not a well-formed command line; task only specifies E/D lines.
            // For safety, treat unknown as ERR? Task says lines are E/D.
            // We'll print ERR for malformed commands that aren't empty.
            // But if it's "E" alone? Not matching spec. We'll handle gracefully.
            // Actually spec says input lines are "E <s>" or "D <s>".
            // We'll just handle what's given.
            // If malformed, print ERR.
            std::cout << "ERR\n";
            continue;
        }

        char cmd = line[0];
        std::string s = line.substr(2);

        if (cmd == 'E') {
            std::string out;
            size_t i = 0;
            while (i < s.size()) {
                char c = s[i];
                size_t j = i;
                while (j < s.size() && s[j] == c) ++j;
                size_t count = j - i;
                out += std::to_string(count);
                out += c;
                i = j;
            }
            std::cout << out << '\n';
        } else if (cmd == 'D') {
            std::string out;
            size_t i = 0;
            bool ok = true;
            while (i < s.size()) {
                // Parse count: must be >= 1, no leading zeros, digits only.
                if (!std::isdigit(static_cast<unsigned char>(s[i]))) { ok = false; break; }
                if (s[i] == '0') { ok = false; break; } // leading zero or zero count
                size_t start = i;
                while (i < s.size() && std::isdigit(static_cast<unsigned char>(s[i]))) ++i;
                if (i == start) { ok = false; break; }
                // Next must be a letter.
                if (i >= s.size() || !std::isalpha(static_cast<unsigned char>(s[i]))) { ok = false; break; }
                char letter = s[i];
                ++i;
                // Parse count value.
                unsigned long long count = 0;
                for (size_t k = start; k < i - 1; ++k) {
                    count = count * 10 + (s[k] - '0');
                    // Avoid overflow; cap at something reasonable.
                    if (count > 100000000ULL) { ok = false; break; }
                }
                if (!ok) break;
                out.append(static_cast<size_t>(count), letter);
            }
            if (!ok) {
                std::cout << "ERR\n";
            } else {
                std::cout << out << '\n';
            }
        } else {
            std::cout << "ERR\n";
        }
    }
    return 0;
}
