#include <iostream>
#include <string>
#include <vector>
#include <cctype>
#include <charconv>
#include <algorithm>

using namespace std;

struct Date {
    int y, m, d;
};

constexpr int days_in_month[] = {0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
constexpr const char* weekday_names[] = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};

bool is_leap(int y) {
    if (y % 4 != 0) return false;
    if (y % 100 != 0) return true;
    return y % 400 == 0;
}

int days_in_date(int y, int m) {
    if (m == 2) return is_leap(y) ? 29 : 28;
    return days_in_month[m];
}

bool is_valid_date(const Date& date) {
    if (date.y < 1 || date.y > 9999) return false;
    if (date.m < 1 || date.m > 12) return false;
    if (date.d < 1 || date.d > days_in_date(date.y, date.m)) return false;
    return true;
}

void parse_date(const string& s, Date& date) {
    date.y = stoi(s.substr(0, 4));
    date.m = stoi(s.substr(5, 2));
    date.d = stoi(s.substr(8, 2));
}

bool parse_date_str(const string& s, Date& date) {
    if (s.size() != 10) return false;
    if (s[4] != '-' || s[7] != '-') return false;
    for (int i = 0; i < 10; ++i) {
        if (i == 4 || i == 7) continue;
        if (!isdigit(s[i])) return false;
    }
    parse_date(s, date);
    return is_valid_date(date);
}

int date_to_days(const Date& date) {
    int y = date.y;
    int m = date.m;
    int d = date.d;

    int total = 0;
    for (int i = 1; i < y; ++i) {
        total += is_leap(i) ? 366 : 365;
    }
    for (int i = 1; i < m; ++i) {
        total += days_in_date(y, i);
    }
    total += d - 1;
    return total;
}

Date days_to_date(int days) {
    int y = 1;
    int d = days;
    while (true) {
        int dy = is_leap(y) ? 366 : 365;
        if (d < dy) break;
        d -= dy;
        y++;
    }

    int m = 1;
    while (true) {
        int dm = days_in_date(y, m);
        if (d < dm) break;
        d -= dm;
        m++;
    }

    return {y, m, d + 1};
}

void print_date(const Date& date) {
    printf("%04d-%02d-%02d", date.y, date.m, date.d);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;

        vector<string> tokens;
        string token;
        for (char c : line) {
            if (isspace(c)) {
                if (!token.empty()) {
                    tokens.push_back(token);
                    token.clear();
                }
            } else {
                token += c;
            }
        }
        if (!token.empty()) tokens.push_back(token);

        if (tokens.empty()) {
            cout << "ERR\n";
            continue;
        }

        if (tokens.size() == 3 && tokens[1] == "+") {
            Date d;
            if (!parse_date_str(tokens[0], d)) {
                cout << "ERR\n";
                continue;
            }
            int n;
            auto [ptr, ec] = from_chars(tokens[2].data(), tokens[2].data() + tokens[2].size(), n);
            if (ec != errc() || ptr != tokens[2].data() + tokens[2].size()) {
                cout << "ERR\n";
                continue;
            }

            int days = date_to_days(d) + n;
            if (days < 0 || days > date_to_days({9999, 12, 31})) {
                cout << "ERR\n";
                continue;
            }
            Date result = days_to_date(days);
            print_date(result);
            cout << '\n';
        } else if (tokens.size() == 3 && tokens[1] == "-") {
            Date d1, d2;
            if (!parse_date_str(tokens[0], d1) || !parse_date_str(tokens[2], d2)) {
                cout << "ERR\n";
                continue;
            }
            if (!is_valid_date(d1) || !is_valid_date(d2)) {
                cout << "ERR\n";
                continue;
            }

            int days1 = date_to_days(d1);
            int days2 = date_to_days(d2);
            int diff = days1 - days2;
            cout << diff << '\n';
        } else if (tokens.size() == 2 && tokens[0] == "weekday") {
            Date d;
            if (!parse_date_str(tokens[1], d)) {
                cout << "ERR\n";
                continue;
            }
            if (!is_valid_date(d)) {
                cout << "ERR\n";
                continue;
            }

            int days = date_to_days(d);
            int weekday = days % 7;
            cout << weekday_names[weekday] << '\n';
        } else {
            cout << "ERR\n";
        }
    }

    return 0;
}
