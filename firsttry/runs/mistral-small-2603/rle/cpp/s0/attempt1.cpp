#include <iostream>
#include <string>
#include <cctype>
#include <vector>

void encode(const std::string& s) {
    if (s.empty()) {
        std::cout << '\n';
        return;
    }
    char current = s[0];
    int count = 1;
    for (size_t i = 1; i < s.size(); ++i) {
        if (s[i] == current) {
            ++count;
        } else {
            std::cout << count << current;
            current = s[i];
            count = 1;
        }
    }
    std::cout << count << current << '\n';
}

bool decode(const std::string& s) {
    if (s.empty()) {
        std::cout << '\n';
        return true;
    }
    size_t i = 0;
    while (i < s.size()) {
        size_t j = i;
        while (j < s.size() && isdigit(s[j])) ++j;
        if (j == i) return false; // No digit at start
        if (j == s.size()) return false; // No letter after digits
        std::string num_str = s.substr(i, j - i);
        int num;
        try {
            num = std::stoi(num_str);
        } catch (...) {
            return false;
        }
        if (num < 1) return false;
        if (j + 1 > s.size()) return false; // No letter after number
        char letter = s[j];
        if (!isalpha(letter)) return false;
        // Print repeated letters
        for (int k = 0; k < num; ++k) {
            std::cout << letter;
        }
        i = j + 1;
    }
    std::cout << '\n';
    return true;
}

int main() {
    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        if (line.size() < 2 || line[1] != ' ') {
            std::cout << "ERR\n";
            continue;
        }
        char cmd = line[0];
        std::string arg = line.substr(2);
        if (cmd == 'E') {
            encode(arg);
        } else if (cmd == 'D') {
            if (!decode(arg)) {
                std::cout << "ERR\n";
            }
        } else {
            std::cout << "ERR\n";
        }
    }
    return 0;
}
