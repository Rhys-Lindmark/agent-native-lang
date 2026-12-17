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
    try {
        date.y = stoi(s.substr(0, 4));
        date.m = stoi(s.substr(5, 2));
        date.d = stoi(s.substr(8, 2));
    } catch (...) { return false; }
    if (date.y < 1 || date.y > 9999 || date.m < 1 || date.m > 12 || date.d < 1) return false;
    if (date.d > days_in_month(date.m, date.y)) return false;
    return true;
}

long long date_to_abs(Date date) {
    int y = date.y;
    int m = date.m;
    if (m <= 2) {
        y--;
        m += 12;
    }
    // Formula for Gregorian ordinal date
    return 365LL * y + y / 4 - y / 100 + y / 400 + (153LL * m - 459) / 5 + date.d - 306;
}

Date abs_to_date(long long n) {
    // Approximation for year
    long long y = (400LL * n + 591) / 146097;
    long long d_offset = n - date_to_abs({(int)y, 1, 1});
    if (d_offset < 0) {
        y--;
        d_offset = n - date_to_abs({(int)y, 1, 1});
    }
    
    Date date;
    date.y = (int)y;
    date.m = 1;
    while (date.m <= 12 && d_offset >= days_in_month(date.m, date.y)) {
        d_offset -= days_in_month(date.m, date.y);
        date.m++;
    }
    date.d = (int)d_offset + 1;
    return date;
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
            // 0001-01-01 was a Monday
            static const string wdays[] = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};
            cout << wdays[abs_days % 7] << "\n";
        } else {
            Date d1;
            if (!parse_date(first, d1)) { cout << "ERR\n"; continue; }
            string op;
            if (!(ss >> op)) { cout << "ERR\n"; continue; }
            if (op == "+") {
                long long n;
                if (!(ss >> n)) { cout << "ERR\n"; continue; }
                long long res_abs = date_to_abs(d1) + n;
                Date res_date = abs_to_date(res_abs);
                if (res_date.y < 1 || res_date.y > 9999 || date_to_abs(res_date) != res_abs) {
                    cout << "ERR\n";
                } else {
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
