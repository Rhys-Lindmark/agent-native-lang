#include <iostream>
#include <string>
#include <sstream>
#include <vector>
#include <iomanip>
#include <cmath>

// Proleptic Gregorian calendar utilities

bool is_leap(int y) {
    return (y % 4 == 0 && y % 100 != 0) || (y % 400 == 0);
}

int days_in_month(int y, int m) {
    static const int dm[] = {31,28,31,30,31,30,31,31,30,31,30,31};
    if (m == 2 && is_leap(y)) return 29;
    return dm[m-1];
}

// Convert date to a day number (days since 0001-01-01, which is day 0)
long long date_to_days(int y, int m, int d) {
    // Count days in full years before y
    long long days = 0;
    for (int yy = 1; yy < y; ++yy) {
        days += is_leap(yy) ? 366 : 365;
    }
    // Count days in months before m in year y
    for (int mm = 1; mm < m; ++mm) {
        days += days_in_month(y, mm);
    }
    // Add remaining days (d - 1 because Jan 1 is day 0 of the year)
    days += (d - 1);
    return days;
}

// Convert day number back to date. Returns false if out of range [0001-01-01, 9999-12-31]
bool days_to_date(long long n, int &y, int &m, int &d) {
    if (n < 0) return false;
    
    // Estimate year: average ~365.2425 days per year
    // Start with an estimate and adjust
    y = static_cast<int>(n / 365) + 1;
    if (y < 1) y = 1;
    if (y > 9999) y = 9999;
    
    // Adjust year downward if too high
    while (y > 1) {
        long long start_of_year = date_to_days(y, 1, 1);
        if (start_of_year <= n) break;
        --y;
    }
    
    // Adjust year upward if too low
    while (y < 9999) {
        long long end_of_year = date_to_days(y+1, 1, 1);
        if (end_of_year > n) break;
        ++y;
    }
    
    // Now find month within year y
    long long start_of_y = date_to_days(y, 1, 1);
    long long rem = n - start_of_y;
    
    for (m = 1; m <= 12; ++m) {
        int dim = days_in_month(y, m);
        if (rem < dim) {
            d = static_cast<int>(rem) + 1;
            return true;
        }
        rem -= dim;
    }
    
    return false; // Should not happen if logic is correct
}

bool valid_date(int y, int m, int d) {
    if (y < 1 || y > 9999) return false;
    if (m < 1 || m > 12) return false;
    if (d < 1 || d > days_in_month(y, m)) return false;
    return true;
}

std::string format_date(int y, int m, int d) {
    char buf[16];
    snprintf(buf, sizeof(buf), "%04d-%02d-%02d", y, m, d);
    return std::string(buf);
}

bool parse_date(const std::string& s, int &y, int &m, int &d) {
    if (s.size() != 10) return false;
    if (s[4] != '-' || s[7] != '-') return false;
    
    // Check all digits
    for (int i = 0; i < 10; ++i) {
        if (i == 4 || i == 7) continue;
        if (!isdigit(s[i])) return false;
    }
    
    try {
        y = std::stoi(s.substr(0, 4));
        m = std::stoi(s.substr(5, 2));
        d = std::stoi(s.substr(8, 2));
    } catch (...) {
        return false;
    }
    
    return valid_date(y, m, d);
}

std::string weekday_name(int y, int m, int d) {
    // 0001-01-01 was a Monday. Let's verify with known dates.
    // Actually, let's use Zeller's congruence or compute from a known reference.
    // Known: 2024-01-01 is Monday.
    // Let's compute days since 0001-01-01 and take mod 7.
    // We need to know what day 0001-01-01 was.
    // Historical fact: In proleptic Gregorian, 0001-01-01 is a Monday.
    // Let me double-check: 2024-01-01 is Monday.
    // Days from 0001-01-01 to 2024-01-01:
    long long days = date_to_days(2024, 1, 1);
    // If 0001-01-01 is Monday (day 0 -> Monday), then day % 7 gives:
    // 0=Mon, 1=Tue, ..., 6=Sun
    // Let's check: 2024-01-01 should be Monday, so days % 7 should be 0.
    
    long long total_days = date_to_days(y, m, d);
    int wd = static_cast<int>(total_days % 7);
    // 0 = Monday, 1 = Tuesday, ..., 6 = Sunday
    static const char* names[] = {"Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"};
    return names[wd];
}

int main() {
    std::string line;
    while (std::getline(std::cin, line)) {
        // Skip blank lines? The problem says "Each non-blank input line". 
        // But we still print one line per query. If blank, maybe skip? 
        // Let's assume blank lines are not queries and don't produce output.
        if (line.empty()) continue;
        
        std::istringstream iss(line);
        std::string token;
        
        // Try to detect the type of query
        // Possible formats:
        // D + N
        // D1 - D2
        // weekday D
        
        std::vector<std::string> tokens;
        while (iss >> token) {
            tokens.push_back(token);
        }
        
        if (tokens.empty()) continue;
        
        bool error = false;
        std::string result;
        
        if (tokens[0] == "weekday") {
            // Format: weekday D
            if (tokens.size() != 2) {
                error = true;
            } else {
                int y, m, d;
                if (!parse_date(tokens[1], y, m, d)) {
                    error = true;
                } else {
                    result = weekday_name(y, m, d);
                }
            }
        } else {
            // Must be either "D + N" or "D1 - D2"
            // First token should be a date
            if (tokens.size() != 3) {
                error = true;
            } else {
                int y1, m1, d1;
                if (!parse_date(tokens[0], y1, m1, d1)) {
                    error = true;
                } else {
                    std::string op = tokens[1];
                    std::string val_str = tokens[2];
                    
                    if (op == "+") {
                        // Parse integer N
                        long long N = 0;
                        try {
                            size_t pos;
                            N = std::stoll(val_str, &pos);
                            if (pos != val_str.size()) {
                                error = true;
                            }
                        } catch (...) {
                            error = true;
                        }
                        
                        if (!error) {
                            long long current_days = date_to_days(y1, m1, d1);
                            long long new_days = current_days + N;
                            
                            int ny, nm, nd;
                            if (!days_to_date(new_days, ny, nm, nd)) {
                                error = true;
                            } else {
                                result = format_date(ny, nm, nd);
                            }
                        }
                    } else if (op == "-") {
                        // Second operand should be a date
                        int y2, m2, d2;
                        if (!parse_date(val_str, y2, m2, d2)) {
                            error = true;
                        } else {
                            long long days1 = date_to_days(y1, m1, d1);
                            long long days2 = date_to_days(y2, m2, d2);
                            long long diff = days1 - days2;
                            result = std::to_string(diff);
                        }
                    } else {
                        error = true;
                    }
                }
            }
        }
        
        if (error) {
            std::cout << "ERR" << std::endl;
        } else {
            std::cout << result << std::endl;
        }
    }
    
    return 0;
}
