#include <iostream>
#include <string>
#include <vector>
#include <algorithm>

using namespace std;

struct Version {
    string original;
    int input_index;
    
    // Numerical parts (stored as strings to handle up to 30 digits)
    string major, minor, patch;
    
    // Prerelease parts
    vector<string> prerelease;
    bool has_prerelease = false;

    // Comparison helper for numeric strings
    static int compare_numeric(const string& a, const string& b) {
        if (a.size() != b.size()) return a.size() < b.size() ? -1 : 1;
        if (a < b) return -1;
        if (a > b) return 1;
        return 0;
    }

    // Check if string is purely digits
    static bool is_numeric(const string& s) {
        if (s.empty()) return false;
        for (char c : s) if (!isdigit(static_cast<unsigned char>(c))) return false;
        return true;
    }
};

bool isValidIdentifier(const string& s, bool allow_leading_zero) {
    if (s.empty()) return false;
    for (char c : s) if (!isalnum(static_cast<unsigned char>(c)) && c != '-') return false;
    if (!allow_leading_zero && Version::is_numeric(s)) {
        if (s.size() > 1 && s[0] == '0') return false;
    }
    return true;
}

bool parse_strict(const string& line, Version& v) {
    if (line.empty()) return false;
    size_t pos = 0;
    
    auto get_num = [&]() {
        size_t start = pos;
        while (pos < line.size() && isdigit(static_cast<unsigned char>(line[pos]))) pos++;
        string s = line.substr(start, pos - start);
        if (s.empty()) return string("INVALID");
        if (s.size() > 1 && s[0] == '0') return string("INVALID");
        return s;
    };

    v.major = get_num(); if (v.major == "INVALID") return false;
    if (pos >= line.size() || line[pos] != '.') return false; pos++;
    v.minor = get_num(); if (v.minor == "INVALID") return false;
    if (pos >= line.size() || line[pos] != '.') return false; pos++;
    v.patch = get_num(); if (v.patch == "INVALID") return false;

    if (pos < line.size()) {
        if (line[pos] == '-') {
            pos++;
            v.has_prerelease = true;
            while (pos < line.size() && line[pos] != '+') {
                size_t start = pos;
                while (pos < line.size() && line[pos] != '.' && line[pos] != '+') pos++;
                string id = line.substr(start, pos - start);
                if (!isValidIdentifier(id, false)) return false;
                v.prerelease.push_back(id);
                if (pos < line.size() && line[pos] == '.') pos++;
            }
        } else if (line[pos] == '+') {
            pos++;
        } else return false;

        if (pos < line.size() && line[pos] == '+') {
            pos++;
            while (pos < line.size()) {
                size_t start = pos;
                while (pos < line.size() && line[pos] != '.') pos++;
                string id = line.substr(start, pos - start);
                if (id.empty()) return false;
                for (char c : id) if (!isalnum(static_cast<unsigned char>(c)) && c != '-') return false;
                if (pos < line.size() && line[pos] == '.') pos++;
            }
        } else if (pos < line.size()) return false;
    }
    return pos == line.size();
}

bool compareVersions(const Version& a, const Version& b) {
    if (Version::compare_numeric(a.major, b.major) != 0) return Version::compare_numeric(a.major, b.major) < 0;
    if (Version::compare_numeric(a.minor, b.minor) != 0) return Version::compare_numeric(a.minor, b.minor) < 0;
    if (Version::compare_numeric(a.patch, b.patch) != 0) return Version::compare_numeric(a.patch, b.patch) < 0;
    
    if (a.has_prerelease && !b.has_prerelease) return true;
    if (!a.has_prerelease && b.has_prerelease) return false;
    if (!a.has_prerelease && !b.has_prerelease) return false;

    size_t len = min(a.prerelease.size(), b.prerelease.size());
    for (size_t i = 0; i < len; ++i) {
        bool a_num = Version::is_numeric(a.prerelease[i]);
        bool b_num = Version::is_numeric(b.prerelease[i]);
        if (a_num && b_num) {
            int cmp = Version::compare_numeric(a.prerelease[i], b.prerelease[i]);
            if (cmp != 0) return cmp < 0;
        } else if (!a_num && !b_num) {
            if (a.prerelease[i] != b.prerelease[i]) return a.prerelease[i] < b.prerelease[i];
        } else {
            return a_num; // numeric is lower than non-numeric
        }
    }
    return a.prerelease.size() < b.prerelease.size();
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    string line;
    vector<Version> valid_versions;
    int invalid_count = 0;
    int index = 0;

    while (getline(cin, line)) {
        if (line.empty()) continue;
        Version v;
        if (parse_strict(line, v)) {
            v.input_index = index++;
            valid_versions.push_back(v);
        } else {
            invalid_count++;
            index++;
        }
    }

    stable_sort(valid_versions.begin(), valid_versions.end(), compareVersions);

    for (const auto& v : valid_versions) {
        cout << v.original << "\n";
    }
    cout << "invalid " << invalid_count << endl;

    return 0;
}
