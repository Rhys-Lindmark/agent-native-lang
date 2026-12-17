#include <iostream>
#include <string>
#include <cctype>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        char cmd = line[0];
        std::string s;
        if (line.size() > 2) {
            s = line.substr(2);
        } else if (line.size() == 1) {
            // No space? treat as empty s
            s = "";
        } else {
            // line.size() == 2, means "E " or "D " with empty s
            s = "";
        }

        if (cmd == 'E') {
            std::string out;
            size_t i = 0;
            while (i < s.size()) {
                char c = s[i];
                size_t j = i;
                while (j < s.size() && s[j] == c) ++j;
                out += std::to_string(j - i);
                out += c;
                i = j;
            }
            std::cout << out << '\n';
        } else if (cmd == 'D') {
            std::string out;
            bool ok = true;
            size_t i = 0;
            while (i < s.size()) {
                if (!std::isdigit(static_cast<unsigned char>(s[i]))) {
                    ok = false;
                    break;
                }
                if (s[i] == '0') {
                    // leading zero or zero count -> invalid
                    ok = false;
                    break;
                }
                size_t start = i;
                while (i < s.size() && std::isdigit(static_cast<unsigned char>(s[i]))) ++i;
                std::string numStr = s.substr(start, i - start);
                if (i >= s.size() || !std::isalpha(static_cast<unsigned char>(s[i]))) {
                    ok = false;
                    break;
                }
                char letter = s[i];
                ++i;
                // parse count
                unsigned long long count = 0;
                for (char ch : numStr) {
                    count = count * 10 + (ch - '0');
                    if (count > 100000000ULL) {
                        // avoid overflow; but still need to output something
                        // We'll just cap and mark potentially huge; but for correctness
                        // we can keep parsing in unsigned long long and rely on tests
                    }
                }
                out.append(static_cast<size_t>(count), letter);
            }
            if (ok) {
                std::cout << out << '\n';
            } else {
                std::cout << "ERR\n";
            }
        } else {
            // Unknown command; not specified, but we can just ignore or print ERR
            // Task says each input line is E or D, so this shouldn't happen.
            std::cout << "ERR\n";
        }
    }
    return 0;
}
