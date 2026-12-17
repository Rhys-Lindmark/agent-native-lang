#include <iostream>
#include <string>
#include <sstream>
#include <vector>
#include <algorithm>
#include <cctype>

using namespace std;

// Days from 0001-01-01 to a given date (proleptic Gregorian)
long long daysFromEpoch(int y, int m, int d) {
    // Days before year y
    long long yy = y - 1;
    long long days = yy * 365 + yy / 4 - yy / 100 + yy / 400;
    // Days before month m in year y
    static const int mdays[] = {0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
    for (int i = 1; i < m; ++i) {
        days += mdays[i];
        if (i == 2) {
            bool leap = (y % 4 == 0 && (y % 100 != 0 || y % 400 == 0));
            if (leap) days += 1;
        }
    }
    days += d - 1;
    return days;
}

bool isLeap(int y) {
    return (y % 4 == 0 && (y % 100 != 0 || y % 400 == 0));
}

int daysInMonth(int y, int m) {
    static const int mdays[] = {0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
    if (m == 2 && isLeap(y)) return 29;
    return mdays[m];
}

bool validDate(int y, int m, int d) {
    if (y < 1 || y > 9999) return false;
    if (m < 1 || m > 12) return false;
    if (d < 1 || d > daysInMonth(y, m)) return false;
    return true;
}

// Convert days since 0001-01-01 back to date
void dateFromDays(long long days, int &y, int &m, int &d) {
    // Binary search year
    int lo = 1, hi = 9999, year = 1;
    while (lo <= hi) {
        int mid = (lo + hi) / 2;
        long long start = daysFromEpoch(mid, 1, 1);
        if (start <= days) {
            year = mid;
            lo = mid + 1;
        } else {
            hi = mid - 1;
        }
    }
    y = year;
    long long rem = days - daysFromEpoch(y, 1, 1);
    m = 1;
    while (true) {
        int dim = daysInMonth(y, m);
        if (rem < dim) break;
        rem -= dim;
        m++;
    }
    d = (int)rem + 1;
}

bool parseDate(const string &s, int &y, int &m, int &d) {
    if (s.size() != 10) return false;
    if (s[4] != '-' || s[7] != '-') return false;
    for (int i = 0; i < 10; ++i) {
        if (i == 4 || i == 7) continue;
        if (!isdigit((unsigned char)s[i])) return false;
    }
    y = stoi(s.substr(0, 4));
    m = stoi(s.substr(5, 2));
    d = stoi(s.substr(8, 2));
    return validDate(y, m, d);
}

bool parseInt(const string &s, long long &v) {
    if (s.empty()) return false;
    size_t i = 0;
    bool neg = false;
    if (s[0] == '-') { neg = true; i = 1; if (s.size() == 1) return false; }
    if (s[0] == '+') { i = 1; if (s.size() == 1) return false; }
    long long val = 0;
    for (; i < s.size(); ++i) {
        if (!isdigit((unsigned char)s[i])) return false;
        val = val * 10 + (s[i] - '0');
        if (val > 100000000000000000LL) return false;
    }
    v = neg ? -val : val;
    return true;
}

string formatDate(int y, int m, int d) {
    char buf[16];
    snprintf(buf, sizeof(buf), "%04d-%02d-%02d", y, m, d);
    return string(buf);
}

const char* weekdayName(long long days) {
    // 0001-01-01 is Monday
    static const char* names[] = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};
    long long idx = ((days % 7) + 7) % 7;
    return names[idx];
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string line;
    while (getline(cin, line)) {
        // Trim
        size_t start = line.find_first_not_of(" \t\r\n");
        if (start == string::npos) continue; // blank line
        size_t end = line.find_last_not_of(" \t\r\n");
        string s = line.substr(start, end - start + 1);

        // Tokenize by single space
        vector<string> tokens;
        {
            size_t pos = 0;
            while (pos < s.size()) {
                size_t sp = s.find(' ', pos);
                if (sp == string::npos) {
                    tokens.push_back(s.substr(pos));
                    break;
                } else {
                    tokens.push_back(s.substr(pos, sp - pos));
                    pos = sp + 1;
                }
            }
        }

        bool ok = false;
        string output;

        if (tokens.size() == 3 && tokens[1] == "+") {
            int y, m, d;
            long long n;
            if (parseDate(tokens[0], y, m, d) && parseInt(tokens[2], n)) {
                long long base = daysFromEpoch(y, m, d);
                long long res = base + n;
                long long maxDays = daysFromEpoch(9999, 12, 31);
                if (res >= 0 && res <= maxDays) {
                    int ry, rm, rd;
                    dateFromDays(res, ry, rm, rd);
                    output = formatDate(ry, rm, rd);
                    ok = true;
                }
            }
        } else if (tokens.size() == 3 && tokens[1] == "-") {
            int y1, m1, d1, y2, m2, d2;
            if (parseDate(tokens[0], y1, m1, d1) && parseDate(tokens[2], y2, m2, d2)) {
                long long diff = daysFromEpoch(y1, m1, d1) - daysFromEpoch(y2, m2, d2);
                output = to_string(diff);
                ok = true;
            }
        } else if (tokens.size() == 2 && tokens[0] == "weekday") {
            int y, m, d;
            if (parseDate(tokens[1], y, m, d)) {
                long long days = daysFromEpoch(y, m, d);
                output = weekdayName(days);
                ok = true;
            }
        }

        if (ok) {
            cout << output << "\n";
        } else {
            cout << "ERR\n";
        }
    }

    return 0;
}
