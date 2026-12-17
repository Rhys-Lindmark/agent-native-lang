#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <cctype>
#include <numeric>
#include <optional>

struct Fraction {
    long long num;
    long long den;

    Fraction(long long n = 0, long long d = 1) : num(n), den(d) {
        normalize();
    }

    void normalize() {
        if (den < 0) {
            num = -num;
            den = -den;
        }
        long long g = std::gcd(std::abs(num), den);
        num /= g;
        den /= g;
    }

    Fraction operator+(const Fraction& other) const {
        return Fraction(num * other.den + other.num * den, den * other.den);
    }

    Fraction& operator+=(const Fraction& other) {
        *this = *this + other;
        return *this;
    }
};

bool is_valid_number(const std::string& s, long long& value) {
    if (s.empty()) return false;

    size_t i = 0;
    if (s[i] == '-') {
        if (s.size() == 1) return false;
        i++;
    }

    if (i == s.size()) return false;

    for (; i < s.size(); ++i) {
        if (!isdigit(s[i])) return false;
    }

    try {
        value = std::stoll(s);
    } catch (...) {
        return false;
    }

    return value >= -1000000000 && value <= 1000000000;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::vector<long long> numbers;
    std::string line;
    int line_num = 0;

    while (true) {
        std::getline(std::cin, line);
        line_num++;

        if (std::cin.eof() && line.empty()) break;

        if (line.empty()) {
            continue;
        }

        long long value;
        if (!is_valid_number(line, value)) {
            std::cout << "ERR " << line_num << "\n";
            return 0;
        }

        numbers.push_back(value);
    }

    if (numbers.empty()) {
        std::cout << "EMPTY\n";
        return 0;
    }

    long long sum = std::accumulate(numbers.begin(), numbers.end(), 0LL);
    long long min_val = *std::min_element(numbers.begin(), numbers.end());
    long long max_val = *std::max_element(numbers.begin(), numbers.end());

    std::sort(numbers.begin(), numbers.end());
    size_t n = numbers.size();
    long long median = numbers[(n - 1) / 2];

    Fraction sum_frac(sum, 1);
    Fraction mean = sum_frac;
    mean.den = n;
    mean.normalize();

    std::cout << "sum " << sum << "\n";
    std::cout << "min " << min_val << " max " << max_val << "\n";
    std::cout << "median " << median << "\n";
    std::cout << "mean " << mean.num << "/" << mean.den << "\n";

    return 0;
}
