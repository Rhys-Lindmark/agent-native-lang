#include <iostream>
#include <string>
#include <vector>
#include <charconv>
#include <algorithm>
#include <cctype>

using namespace std;

struct Date {
    int year;
    int month;
    int day;
};

constexpr int days_in_month[] = {0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};

bool is_leap(int year) {
    if (year % 4 != 0) return false;
    if (year % 100 != 0) return true;
    if (year % 400 != 0) return false;
    return true;
}

int days_in_year(int year) {
    return is_leap(year) ? 366 : 365;
}

int days_from_epoch(Date d) {
    int total = 0;
    // Years from 1 to d.year-1
    for (int y = 1; y < d.year; ++y) {
        total += days_in_year(y);
    }
    // Months in d.year
    for (int m = 1; m < d.month; ++m) {
        total += days_in_month[m];
        if (m == 2 && is_leap(d.year)) total++;
    }
    // Days
    total += d.day - 1;
    return total;
}

Date date_from_days(int days) {
    Date d{1, 1, 1};
    // Years
    while (days >= days_in_year(d.year)) {
        days -= days_in_year(d.year);
        d.year++;
    }
    // Months
    while (days >= (days_in_month[d.month] + (d.month == 2 && is_leap(d.year) ? 1 : 0))) {
        days -= (days_in_month[d.month] + (d.month == 2 && is_leap(d.year) ? 1 : 0));
        d.month++;
    }
    // Days
    d.day += days;
    return d;
}

Date parse_date(const string& s) {
    if (s.size() != 10 || s[4] != '-' || s[7] != '-') return {0,0,0};
    int year, month, day;
    auto [p1, ec1] = from_chars(s.data(), s.data() + 4, year);
    auto [p2, ec2] = from_chars(s.data() + 5, s.data() + 7, month);
    auto [p3, ec3] = from_chars(s.data() + 8, s.data() + 10, day);
    if (ec1 != errc{} || ec2 != errc{} || ec3 != errc{} || p1 != s.data()+4 || p2 != s.data()+7 || p3 != s.data()+10) {
        return {0,0,0};
    }
    if (year < 1 || year > 9999 || month < 1 || month > 12) return {0,0,0};
    int dim = days_in_month[month];
    if (month == 2 && is_leap(year)) dim++;
    if (day < 1 || day > dim) return {0,0,0};
    return {year, month, day};
}

string format_date(Date d) {
    char buf[11];
    snprintf(buf, sizeof(buf), "%04d-%02d-%02d", d.year, d.month, d.day);
    return string(buf);
}

constexpr const char* weekdays[] = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;

        vector<string> tokens;
        size_t start = 0;
        size_t end = line.find(' ');
        while (end != string::npos) {
            if (end > start) tokens.push_back(line.substr(start, end - start));
            start = end + 1;
            end = line.find(' ', start);
        }
        if (start < line.size()) tokens.push_back(line.substr(start));

        if (tokens.empty()) {
            cout << "ERR\n";
            continue;
        }

        if (tokens.size() == 3) {
            if (tokens[1] == "+") {
                Date d = parse_date(tokens[0]);
                if (d.year == 0) {
                    cout << "ERR\n";
                    continue;
                }
                int n;
                auto [p, ec] = from_chars(tokens[2].data(), tokens[2].data() + tokens[2].size(), n);
                if (ec != errc{} || p != tokens[2].data() + tokens[2].size()) {
                    cout << "ERR\n";
                    continue;
                }
                int days = days_from_epoch(d) + n;
                if (days < 0 || days >= 3652059) { // 9999-12-31 is 3652058 days from 0001-01-01
                    cout << "ERR\n";
                    continue;
                }
                Date res = date_from_days(days);
                cout << format_date(res) << '\n';
            } else if (tokens[1] == "-") {
                Date d1 = parse_date(tokens[0]);
                Date d2 = parse_date(tokens[2]);
                if (d1.year == 0 || d2.year == 0) {
                    cout << "ERR\n";
                    continue;
                }
                int days1 = days_from_epoch(d1);
                int days2 = days_from_epoch(d2);
                int diff = days1 - days2;
                if (diff < -3652058 || diff > 3652058) {
                    cout << "ERR\n";
                    continue;
                }
                cout << diff << '\n';
            } else {
                cout << "ERR\n";
            }
        } else if (tokens.size() == 2 && tokens[0] == "weekday") {
            Date d = parse_date(tokens[1]);
            if (d.year == 0) {
                cout << "ERR\n";
                continue;
            }
            int days = days_from_epoch(d);
            int wd = days % 7;
            cout << weekdays[wd] << '\n';
        } else {
            cout << "ERR\n";
        }
    }

    return 0;
}
