#include <iostream>
#include <string>
#include <vector>
#include <iomanip>
#include <sstream>

using namespace std;

struct Date {
    int y, m, d;
};

bool is_leap(int y) {
    return (y % 4 == 0 && y % 100 != 0) || (y % 400 == 0);
}

int days_in_month(int m, int y) {
    static const int dims[] = {0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
    if (m == 2 && is_leap(y)) return 29;
    return dims[m];
}

bool validate_date(int y, int m, int d) {
    if (y < 1 || y > 9999) return false;
    if (m < 1 || m > 12) return false;
    if (d < 1 || d > days_in_month(m, y)) return false;
    return true;
}

// Convert date to absolute days since 0001-01-01
long long date_to_abs(Date date) {
    long long y = date.y;
    int m = date.m;
    int d = date.d;
    
    // Days in years before current year
    // Using the formula: 365*y + leap years
    // Leap years: every 4, not 100, but 400.
    // Subtract 1 from y because we are calculating years *completed*
    y--;
    long long days = y * 365 + y / 4 - y / 100 + y / 400;
    
    // Days in months of current year
    static const int dims[] = {0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
    for (int i = 1; i < m; ++i) days += dims[i];
    if (m > 2 && is_leap(date.y)) days++;
    
    days += d;
    return days;
}

// Convert absolute days back to Date
bool abs_to_date(long long abs_days, Date& res) {
    if (abs_days <= 0) return false;
    
    // Estimate year
    long long y = abs_days / 365; 
    // Refine year estimate to handle leap years correctly
    // 400 years = 146097 days
    long long cycles = abs_days / 146097;
    int rem = abs_days % 146097;
    
    long long year = cycles * 400;
    if (rem == 0) {
        // Special case for the end of a 400-year cycle
        year -= 400;
        rem = 146097;
    } else {
        // Find year within the 400-year cycle
        year += (rem - 1) / 365; // Rough guess
        // Adjust for leap days in that window
        while (true) {
            long long dy = date_to_abs({(int)year, 1, 1});
            if (dy > abs_days) {
                year--;
            } else {
                // Check if next year starts after abs_days
                if (date_to_abs({(int)year + 1, 1, 1}) > abs_days) break;
                year++;
            }
        }
    }
    
    res.y = (int)year;
    if (res.y < 1 || res.y > 9999) return false;

    long long current_days = date_to_abs({res.y, 1, 1});
    int d_left = abs_days - current_days + 1;
    
    res.m = 1;
    while (res.m < 12 && d_left > days_in_month(res.m, res.y)) {
        d_left -= days_in_month(res.m, res.y);
        res.m++;
    }
    res.d = d_left;
    
    return validate_date(res.y, res.m, res.d);
}

bool parse_date(string s, Date& d) {
    if (s.length() != 10 || s[4] != '-' || s[7] != '-') return false;
    try {
        d.y = stoi(s.substr(0, 4));
        d.m = stoi(s.substr(5, 2));
        d.d = stoi(s.substr(8, 2));
    } catch (...) { return false; }
    return validate_date(d.y, d.m, d.d);
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;
        
        stringstream ss(line);
        string part1;
        if (!(ss >> part1)) continue;

        if (part1 == "weekday") {
            string d_str;
            if (!(ss >> d_str)) { cout << "ERR\n"; continue; }
            Date d;
            if (!parse_date(d_str, d)) { cout << "ERR\n"; continue; }
            long long abs = date_to_abs(d);
            // 0001-01-01 was a Monday. 
            // (abs - 1) % 7: 0=Mon, 1=Tue... 6=Sun
            string wks[] = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};
            cout << wks[(abs - 1) % 7] << "\n";
        } else {
            // Could be "D + N" or "D1 - D2"
            string op;
            if (!(ss >> op)) { cout << "ERR\n"; continue; }
            
            if (op == "+") {
                string n_str;
                if (!(ss >> n_str)) { cout << "ERR\n"; continue; }
                Date d;
                if (!parse_date(part1, d)) { cout << "ERR\n"; continue; }
                long long n;
                try { n = stoll(n_str); } catch (...) { cout << "ERR\n"; continue; }
                
                long long abs = date_to_abs(d) + n;
                Date res;
                if (!abs_to_date(abs, res)) {
                    cout << "ERR\n";
                } else {
                    cout << setfill('0') << setw(4) << res.y << "-" 
                         << setw(2) << res.m << "-" << setw(2) << res.d << "\n";
                }
            } else if (op == "-") {
                string d2_str;
                if (!(ss >> d2_str)) { cout << "ERR\n"; continue; }
                Date d1, d2;
                if (!parse_date(part1, d1) || !parse_date(d2_str, d2)) {
                    cout << "ERR\n";
                } else {
                    cout << date_to_abs(d1) - date_to_abs(d2) << "\n";
                }
            } else {
                cout << "ERR\n";
            }
        }
    }
    return 0;
}

