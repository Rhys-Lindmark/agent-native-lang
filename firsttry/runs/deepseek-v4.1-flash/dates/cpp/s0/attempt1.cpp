#include <iostream>
#include <string>
#include <sstream>
#include <cctype>
#include <cstdint>

// Proleptic Gregorian calendar helpers.
// Days since 0001-01-01 (which is day 0).

static bool is_leap(int y) {
    return (y % 4 == 0 && y % 100 != 0) || (y % 400 == 0);
}

static int days_in_month(int y, int m) {
    static const int d[] = {0,31,28,31,30,31,30,31,31,30,31,30,31};
    if (m == 2 && is_leap(y)) return 29;
    return d[m];
}

static bool valid_date(int y, int m, int d) {
    if (y < 1 || y > 9999) return false;
    if (m < 1 || m > 12) return false;
    if (d < 1 || d > days_in_month(y, m)) return false;
    return true;
}

// Convert date to day number (0 = 0001-01-01).
static long long to_days(int y, int m, int d) {
    // Days from 0001-01-01 to y-01-01
    long long days = 0;
    // full years before y
    long long yy = y - 1;
    days += yy * 365 + yy / 4 - yy / 100 + yy / 400;
    for (int mm = 1; mm < m; ++mm) days += days_in_month(y, mm);
    days += (d - 1);
    return days;
}

static void from_days(long long days, int &y, int &m, int &d) {
    // Find year
    // approximate
    long long lo = 1, hi = 10000;
    while (lo < hi) {
        long long mid = (lo + hi + 1) / 2;
        if (to_days((int)mid, 1, 1) <= days) lo = mid;
        else hi = mid - 1;
    }
    y = (int)lo;
    long long rem = days - to_days(y, 1, 1);
    m = 1;
    while (true) {
        int dim = days_in_month(y, m);
        if (rem < dim) break;
        rem -= dim;
        ++m;
    }
    d = (int)rem + 1;
}

static std::string format_date(int y, int m, int d) {
    char buf[16];
    std::snprintf(buf, sizeof(buf), "%04d-%02d-%02d", y, m, d);
    return std::string(buf);
}

static bool parse_date(const std::string &s, int &y, int &m, int &d) {
    if (s.size() != 10) return false;
    if (s[4] != '-' || s[7] != '-') return false;
    for (int i : {0,1,2,3,5,6,8,9}) {
        if (!std::isdigit((unsigned char)s[i])) return false;
    }
    y = std::stoi(s.substr(0,4));
    m = std::stoi(s.substr(5,2));
    d = std::stoi(s.substr(8,2));
    return valid_date(y, m, d);
}

static bool parse_int(const std::string &s, long long &v) {
    if (s.empty()) return false;
    size_t i = 0;
    bool neg = false;
    if (s[0] == '+' || s[0] == '-') {
        neg = (s[0] == '-');
        i = 1;
        if (s.size() == 1) return false;
    }
    for (size_t j = i; j < s.size(); ++j) {
        if (!std::isdigit((unsigned char)s[j])) return false;
    }
    try {
        v = std::stoll(s);
    } catch (...) {
        return false;
    }
    (void)neg;
    return true;
}

static const char* weekday_name(long long days) {
    // 0001-01-01 is a Monday (proleptic Gregorian).
    static const char* names[] = {"Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"};
    long long idx = ((days % 7) + 7) % 7;
    return names[idx];
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string line;
    while (std::getline(std::cin, line)) {
        // trim trailing \r
        if (!line.empty() && line.back() == '\r') line.pop_back();
        // blank line -> skip? Task says non-blank input line is a query.
        // We'll treat blank as nothing (skip). But maybe print ERR? Task says non-blank lines are queries.
        // We'll skip blank lines.
        {
            bool blank = true;
            for (char c : line) if (!std::isspace((unsigned char)c)) { blank = false; break; }
            if (blank) continue;
        }

        std::istringstream iss(line);
        std::string t1;
        if (!(iss >> t1)) { std::cout << "ERR\n"; continue; }

        if (t1 == "weekday") {
            std::string ds;
            std::string extra;
            if (!(iss >> ds)) { std::cout << "ERR\n"; continue; }
            if (iss >> extra) { std::cout << "ERR\n"; continue; }
            int y, m, d;
            if (!parse_date(ds, y, m, d)) { std::cout << "ERR\n"; continue; }
            long long days = to_days(y, m, d);
            std::cout << weekday_name(days) << "\n";
        } else {
            // t1 must be a date
            int y1, m1, d1;
            if (!parse_date(t1, y1, m1, d1)) { std::cout << "ERR\n"; continue; }
            std::string op;
            if (!(iss >> op)) { std::cout << "ERR\n"; continue; }
            if (op == "+") {
                std::string ns;
                std::string extra;
                if (!(iss >> ns)) { std::cout << "ERR\n"; continue; }
                if (iss >> extra) { std::cout << "ERR\n"; continue; }
                long long n;
                if (!parse_int(ns, n)) { std::cout << "ERR\n"; continue; }
                long long base = to_days(y1, m1, d1);
                long long res = base + n;
                long long minDay = to_days(1,1,1);
                long long maxDay = to_days(9999,12,31);
                if (res < minDay || res > maxDay) { std::cout << "ERR\n"; continue; }
                int y, m, d;
                from_days(res, y, m, d);
                std::cout << format_date(y, m, d) << "\n";
            } else if (op == "-") {
                std::string ds2;
                std::string extra;
                if (!(iss >> ds2)) { std::cout << "ERR\n"; continue; }
                if (iss >> extra) { std::cout << "ERR\n"; continue; }
                int y2, m2, d2;
                if (!parse_date(ds2, y2, m2, d2)) { std::cout << "ERR\n"; continue; }
                long long diff = to_days(y1, m1, d1) - to_days(y2, m2, d2);
                std::cout << diff << "\n";
            } else {
                std::cout << "ERR\n";
            }
        }
    }
    return 0;
}
