#include <bits/stdc++.h>
using namespace std;

struct Version {
    uint64_t major = 0, minor = 0, patch = 0;
    vector<string> prerelease;
    bool has_prerelease = false;
    string original;

    bool valid_version(const string &s) {
        size_t pos = 0;
        // Major.Minor.Patch
        auto read_num = [&](uint64_t &out) -> bool {
            if (pos >= s.size()) return false;
            size_t start = pos;
            while (pos < s.size() && is_digit(s[pos])) pos++;
            if (pos - start == 0) return false;
            if (pos - start > 1 && s[start] == '0') return false;
            try {
                out = stoull(s.substr(start, pos - start));
            } catch (...) { return false; }
            return true;
        };
        if (!read_num(major)) return false;
        if (pos >= s.size() || s[pos++] != '.') return false;
        if (!read_num(minor)) return false;
        if (pos >= s.size() || s[pos++] != '.') return false;
        if (!read_num(patch)) return false;

        // Optional prerelease
        if (pos < s.size() && s[pos] == '-') {
            has_prerelease = true;
            pos++;
            size_t start = pos;
            while (pos < s.size() && s[pos] != '+') {
                if (!is_ident_char(s[pos])) return false;
                pos++;
            }
            string pre = s.substr(start, pos - start);
            if (pre.empty()) return false;
            // Split prerelease identifiers by '.'
            size_t dot_pos = 0;
            while (dot_pos < pre.size()) {
                size_t next_dot = pre.find('.', dot_pos);
                string id = pre.substr(dot_pos, next_dot - dot_pos);
                if (id.empty()) return false;
                // Check if numeric and no leading zero
                if (all_of(id.begin(), id.end(), ::is_digit)) {
                    if (id.size() > 1 && id[0] == '0') return false;
                }
                prerelease.push_back(id);
                if (next_dot == string::npos) break;
                dot_pos = next_dot + 1;
            }
        }

        // Optional build (ignored)
        if (pos < s.size() && s[pos] == '+') {
            // Skip until end
            pos = s.size();
        }

        return pos == s.size();
    }

private:
    bool is_digit(char c) { return c >= '0' && c <= '9'; }
    bool is_ident_char(char c) { return is_digit(c) || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '-'; }
};

bool compare_identifiers(const string &a, const string &b) {
    auto is_num = [](const string &s) {
        return !s.empty() && all_of(s.begin(), s.end(), [](char c) { return c >= '0' && c <= '9'; });
    };
    bool a_num = is_num(a);
    bool b_num = is_num(b);
    if (a_num && b_num) {
        uint64_t an, bn;
        try {
            an = stoull(a);
            bn = stoull(b);
        } catch (...) { return a < b; }
        if (an != bn) return an < bn;
    } else if (a_num != b_num) {
        return true; // numeric < non-numeric
    } else {
        return a < b;
    }
    return false;
}

bool operator<(const Version &a, const Version &b) {
    if (a.major != b.major) return a.major < b.major;
    if (a.minor != b.minor) return a.minor < b.minor;
    if (a.patch != b.patch) return a.patch < b.patch;
    if (a.has_prerelease != b.has_prerelease) return a.has_prerelease < b.has_prerelease;
    if (a.has_prerelease) {
        size_t n = min(a.prerelease.size(), b.prerelease.size());
        for (size_t i = 0; i < n; ++i) {
            if (!compare_identifiers(a.prerelease[i], b.prerelease[i])) {
                if (compare_identifiers(b.prerelease[i], a.prerelease[i])) return true;
            } else return false;
        }
        return a.prerelease.size() < b.prerelease.size();
    }
    return false;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    vector<Version> valid;
    vector<string> invalid;
    string line;

    while (getline(cin, line)) {
        if (line.empty()) continue;
        Version v;
        v.original = line;
        if (v.valid_version(line)) {
            valid.push_back(v);
        } else {
            invalid.push_back(line);
        }
    }

    stable_sort(valid.begin(), valid.end(), [](const Version &a, const Version &b) {
        return a < b;
    });

    for (const auto &v : valid) {
        cout << v.original << '\n';
    }
    cout << "invalid " << invalid.size() << '\n';

    return 0;
}
