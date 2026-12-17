#include <iostream>
#include <string>
#include <sstream>
#include <vector>
#include <cmath>

// Proleptic Gregorian calendar utilities for years 1..9999

struct Date {
    int year;
    int month;
    int day;
};

bool is_leap(int y) {
    return (y % 4 == 0 && y % 100 != 0) || (y % 400 == 0);
}

int days_in_month(int y, int m) {
    static const int dm[] = {0,31,28,31,30,31,30,31,31,30,31,30,31};
    if (m == 2 && is_leap(y)) return 29;
    return dm[m];
}

// Convert date to a serial number (days since 0001-01-01 = day 0)
long long date_to_serial(const Date& d) {
    // Count days in full years before this year
    long long days = 0;
    int y = d.year - 1;
    // Number of leap years from 1 to y inclusive
    long long leaps = y / 4 - y / 100 + y / 400;
    days = (long long)y * 365 + leaps;
    
    // Add days in previous months of current year
    for (int m = 1; m < d.month; ++m) {
        days += days_in_month(d.year, m);
    }
    
    // Add days in current month (day is 1-based, so subtract 1 to get offset)
    days += d.day - 1;
    
    return days;
}

// Convert serial number back to date. Assumes serial corresponds to a valid date in range.
Date serial_to_date(long long serial) {
    // Binary search or iterative approach for year
    int year = 1;
    while (true) {
        int dim = is_leap(year) ? 366 : 365;
        if (serial < dim) break;
        serial -= dim;
        year++;
    }
    
    int month = 1;
    while (true) {
        int dim = days_in_month(year, month);
        if (serial < dim) break;
        serial -= dim;
        month++;
    }
    
    int day = (int)serial + 1;
    return {year, month, day};
}

bool parse_date(const std::string& s, Date& d) {
    // Format: YYYY-MM-DD
    if (s.size() != 10) return false;
    if (s[4] != '-' || s[7] != '-') return false;
    
    int y, m, dd;
    try {
        y = std::stoi(s.substr(0, 4));
        m = std::stoi(s.substr(5, 2));
        dd = std::stoi(s.substr(8, 2));
    } catch (...) {
        return false;
    }
    
    if (y < 1 || y > 9999) return false;
    if (m < 1 || m > 12) return false;
    if (dd < 1 || dd > days_in_month(y, m)) return false;
    
    d.year = y;
    d.month = m;
    d.day = dd;
    return true;
}

std::string format_date(const Date& d) {
    char buf[16];
    snprintf(buf, sizeof(buf), "%04d-%02d-%02d", d.year, d.month, d.day);
    return std::string(buf);
}

bool in_range(const Date& d) {
    return d.year >= 1 && d.year <= 9999;
}

// Weekday: 0001-01-01 was a Monday.
// Serial 0 -> Monday
// We need to map serial % 7 to weekday name.
// Let's define: Monday=0, Tuesday=1, ..., Sunday=6
const char* weekdays[] = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};

std::string get_weekday_name(long long serial) {
    int w = (int)(serial % 7);
    if (w < 0) w += 7;
    return weekdays[w];
}

void process_line(const std::string& line) {
    // Trim leading/trailing whitespace? The problem says tokens separated by single spaces.
    // But lines might have trailing newline handled by getline.
    // Check for blank/non-blank: if line is empty or only whitespace, skip (not print ERR).
    bool all_ws = true;
    for (char c : line) {
        if (!isspace((unsigned char)c)) { all_ws = false; break; }
    }
    if (all_ws) return;
    
    std::istringstream iss(line);
    std::string tok1, tok2, tok3;
    
    // Try to read first token
    if (!(iss >> tok1)) {
        std::cout << "ERR\n";
        return;
    }
    
    // Case 1: weekday D
    if (tok1 == "weekday") {
        std::string ds;
        if (!(iss >> ds)) {
            std::cout << "ERR\n";
            return;
        }
        // Check no extra tokens
        std::string extra;
        if (iss >> extra) {
            std::cout << "ERR\n";
            return;
        }
        
        Date d;
        if (!parse_date(ds, d)) {
            std::cout << "ERR\n";
            return;
        }
        
        long long ser = date_to_serial(d);
        std::cout << get_weekday_name(ser) << "\n";
        return;
    }
    
    // Cases with dates: D + N or D1 - D2
    // First token should be a date
    Date d1;
    if (!parse_date(tok1, d1)) {
        std::cout << "ERR\n";
        return;
    }
    
    std::string op;
    if (!(iss >> op)) {
        std::cout << "ERR\n";
        return;
    }
    
    if (op == "+") {
        std::string ns;
        if (!(iss >> ns)) {
            std::cout << "ERR\n";
            return;
        }
        std::string extra;
        if (iss >> extra) {
            std::cout << "ERR\n";
            return;
        }
        
        long long n;
        try {
            n = std::stoll(ns);
        } catch (...) {
            std::cout << "ERR\n";
            return;
        }
        
        long long ser = date_to_serial(d1) + n;
        
        // Check if result is within range [0, max_serial_for_9999_12_31]
        // Max serial for 9999-12-31
        Date max_d{9999, 12, 31};
        long long max_ser = date_to_serial(max_d);
        
        if (ser < 0 || ser > max_ser) {
            std::cout << "ERR\n";
            return;
        }
        
        Date result = serial_to_date(ser);
        if (!in_range(result)) {
            std::cout << "ERR\n";
            return;
        }
        
        std::cout << format_date(result) << "\n";
        return;
        
    } else if (op == "-") {
        std::string ds2;
        if (!(iss >> ds2)) {
            std::cout << "ERR\n";
            return;
        }
        std::string extra;
        if (iss >> extra) {
            std::cout << "ERR\n";
            return;
        }
        
        Date d2;
        if (!parse_date(ds2, d2)) {
            std::cout << "ERR\n";
            return;
        }
        
        long long ser1 = date_to_serial(d1);
        long long ser2 = date_to_serial(d2);
        long long diff = ser1 - ser2;
        
        std::cout << diff << "\n";
        return;
        
    } else {
        std::cout << "ERR\n";
        return;
    }
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    
    std::string line;
    while (std::getline(std::cin, line)) {
        process_line(line);
    }
    
    return 0;
}
