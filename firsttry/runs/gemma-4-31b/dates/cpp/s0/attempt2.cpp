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
    static const int days[] = {0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
    if (m == 2 && is_leap(y)) return 29;
    return days[m];
}

bool parse_date(const string& s, Date& date) {
    if (s.length() != 10 || s[4] != '-' || s[7] != '-') return false;
    for(char c : s) if(!isdigit(c) && c != '-') return false;
    try {
        date.y = stoi(s.substr(0, 4));
        date.m = stoi(s.substr(5, 2));
        date.d = stoi(s.substr(8, 2));
    } catch (...) { return false; }
    if (date.y < 1 || date.y > 9999 || date.m < 1 || date.m > 12 || date.d < 1) return false;
    if (date.d > days_in_month(date.m, date.y)) return false;
    return true;
}

// Returns absolute days since 0000-12-31 (proleptic Gregorian)
long long date_to_abs(Date date) {
    long long y = date.y;
    int m = date.m;
    if (m <= 2) {
        y--;
        m += 12;
    }
    // Gregorian ordinal formula
    return 365LL * y + y / 4 - y / 100 + y / 400 + (153LL * m - 457) / 5 + date.d - 306;
}

Date abs_to_date(long long n) {
    // Approximation to find the year
    long long y = (n * 400 + 11) / 146097; // rough estimate
    // Fine tune year
    while (date_to_abs({(int)y + 1, 1, 1}) <= n) y++;
    while (date_to_abs({(int)y, 1, 1}) > n) y--;
    
    long long rem = n - date_to_abs({(int)y, 1, 1}) + 1;
    int m = 1;
    while (m <= 12 && rem > days_in_month(m, (int)y)) {
        rem -= days_in_month(m, (int)y);
        m++;
    }
    return {(int)y, m, (int)rem};
}

string format_date(Date d) {
    ostringstream oss;
    oss << setfill('0') << setw(4) << d.y << "-" << setw(2) << d.m << "-" << setw(2) << d.d;
    return oss.str();
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;
        stringstream ss(line);
        string first;
        if (!(ss >> first)) continue;

        if (first == "weekday") {
            string ds;
            if (!(ss >> ds)) { cout << "ERR\n"; continue; }
            Date d;
            if (!parse_date(ds, d)) { cout << "ERR\n"; continue; }
            long long abs_days = date_to_abs(d);
            // 0001-01-01 was a Monday. 
            // date_to_abs({1,1,1}) is 1.
            // (1 - 1) % 7 = 0 (Monday)
            static const string wdays[] = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};
            cout << wdays[(abs_days - 1) % 7] << "\n";
        } else {
            Date d1;
            if (!parse_date(first, d1)) { cout << "ERR\n"; continue; }
            string op;
            if (!(ss >> op)) { cout << "ERR\n"; continue; }
            if (op == "+") {
                long long n;
                if (!(ss >> n)) { cout << "ERR\n"; continue; }
                long long res_abs = date_to_abs(d1) + n;
                if (res_abs < date_to_abs({1, 1, 1}) || res_abs > date_to_abs({9999, 12, 31})) {
                    cout << "ERR\n";
                } else {
                    Date res_date = abs_to_date(res_abs);
                    cout << format_date(res_date) << "\n";
                }
            } else if (op == "-") {
                string ds2;
                if (!(ss >> ds2)) { cout << "ERR\n"; continue; }
                Date d2;
                if (!parse_date(ds2, d2)) { cout << "ERR\n"; continue; }
                cout << date_to_abs(d1) - date_to_abs(d2) << "\n";
            } else {
                cout << "ERR\n";
            }
        }
    }
    return 0;
}
