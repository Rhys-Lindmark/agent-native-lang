#include <algorithm>
#include <charconv>
#include <iostream>
#include <optional>
#include <string>
#include <vector>

namespace {
    struct Result {
        std::vector<long long> values;
        std::optional<size_t> invalid_line;
    };

    Result read_input() {
        Result res;
        std::string line;
        size_t line_no = 0;

        while (true) {
            bool eof = !std::getline(std::cin, line);
            line_no++;

            if (eof) {
                break;
            }

            // Trim whitespace (though the problem says no spaces in valid lines)
            size_t start = line.find_first_not_of(" \t");
            if (start == std::string::npos) {
                // Empty line
                continue;
            }
            size_t end = line.find_last_not_of(" \t");
            line = line.substr(start, end - start + 1);

            if (line.empty()) {
                continue;
            }

            // Check for leading '-' or '+'
            bool negative = false;
            size_t pos = 0;
            if (line[pos] == '-') {
                negative = true;
                pos++;
            } else if (line[pos] == '+') {
                // Invalid line (only '+' is not allowed)
                res.invalid_line = line_no;
                return res;
            }

            if (pos == line.size()) {
                // Line is just '-' or '+'
                res.invalid_line = line_no;
                return res;
            }

            // Parse digits
            long long value = 0;
            for (; pos < line.size(); ++pos) {
                if (!std::isdigit(static_cast<unsigned char>(line[pos]))) {
                    res.invalid_line = line_no;
                    return res;
                }
                value = value * 10 + (line[pos] - '0');
            }

            if (negative) {
                value = -value;
            }

            // Check range
            constexpr long long min_val = -1'000'000'000;
            constexpr long long max_val =  1'000'000'000;
            if (value < min_val || value > max_val) {
                res.invalid_line = line_no;
                return res;
            }

            res.values.push_back(value);
        }

        return res;
    }

    void print_result(const Result& res) {
        if (res.invalid_line) {
            std::cout << "ERR " << *res.invalid_line << '\n';
            return;
        }

        if (res.values.empty()) {
            std::cout << "EMPTY\n";
            return;
        }

        auto values = res.values;
        std::sort(values.begin(), values.end());

        // Sum
        long long sum = 0;
        for (auto v : values) {
            sum += v;
        }
        std::cout << "sum " << sum << '\n';

        // Min and max
        std::cout << "min " << values.front() << " max " << values.back() << '\n';

        // Median (lower median)
        size_t median_index = (values.size() - 1) / 2;
        std::cout << "median " << values[median_index] << '\n';

        // Mean as reduced fraction
        // We need to compute sum / count in reduced form
        // Since sum can be negative, we have to handle signs carefully
        long long p = sum;
        long long q = static_cast<long long>(values.size());

        // Reduce the fraction
        auto gcd = [](long long a, long long b) {
            a = std::abs(a);
            b = std::abs(b);
            while (b != 0) {
                long long temp = b;
                b = a % b;
                a = temp;
            }
            return a;
        };

        long long common_divisor = gcd(p, q);
        p /= common_divisor;
        q /= common_divisor;

        std::cout << "mean " << p << '/' << q << '\n';
    }
}

int main() {
    auto res = read_input();
    print_result(res);
    return 0;
}
