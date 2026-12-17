#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <stable_sort>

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
        for (char c : s) if (!isdigit(c)) return false;
        return true;
    }
};

bool isValidIdentifier(const string& s, bool allow_leading_zero) {
    if (s.empty()) return false;
    for (char c : s) if (!isalnum(c) && c != '-') return false;
    if (!allow_leading_zero && is_numeric(s)) {
        if (s.size() > 1 && s[0] == '0') return false;
    }
    return true;
}

bool parseVersion(const string& line, Version& v) {
    v.original = line;
    size_t pos = 0;

    auto parse_num = [&]() {
        size_t start = pos;
        while (pos < line.size() && isdigit(line[pos])) pos++;
        string s = line.substr(start, pos - start);
        if (s.empty() || (s.size() > 1 && s[0] == '0')) return string("");
        return s;
    };

    v.major = parse_num();
    if (v.major.empty() || pos >= line.size() || line[pos] != '.') return false;
    pos++;
    v.minor = parse_num();
    if (v.minor.empty() || pos >= line.size() || line[pos] != '.') return false;
    pos++;
    v.patch = parse_num();
    if (v.patch.empty()) return false;

    if (pos < line.size()) {
        if (line[pos] == '-') {
            pos++;
            v.has_prerelease = true;
            string current;
            while (pos < line.size() && line[pos] != '+') {
                if (line[pos] == '.') {
                    if (current.empty() || !isValidIdentifier(current, false)) return false;
                    v.prerelease.push_back(current);
                    current.clear();
                } else {
                    current += line[pos];
                }
                pos++;
            }
            if (current.empty() || !isValidIdentifier(current, false)) return false;
            v.prerelease.push_back(current);
        } else if (line[pos] == '+') {
            // Just skip build metadata for validation purposes
            pos++;
            while (pos < line.size()) {
                if (line[pos] == '.') {
                    // check for empty identifier in build
                    size_t start = pos + 1;
                    pos++;
                    while (pos < line.size() && line[pos] != '.') pos++;
                    if (pos == start) return false;
                } else {
                    if (!isalnum(line[pos]) && line[pos] != '-') return false;
                    pos++;
                }
            }
        } else return false;
    }
    
    // Final check for build metadata if we skipped it
    // The logic above handles the trailing build part. 
    // Let's refine the build part check.
    return pos == line.size();
}

// Re-implementing parse to be more robust
bool parse_strict(const string& line, Version& v) {
    if (line.empty()) return false;
    size_t pos = 0;
    
    auto get_num = [&]() {
        size_t start = pos;
        while (pos < line.size() && isdigit(line[pos])) pos++;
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
                for (char c : id) if (!isalnum(c) && c != '-') return false;
                if (pos < line.size() && line[pos] == '.') pos++;
            }
        } else if (pos < line.size()) return false;
    }
    return true;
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
