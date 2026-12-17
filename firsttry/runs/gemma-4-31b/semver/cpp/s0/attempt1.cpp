#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <numeric>

using namespace std;

// Use __int128_t or string for numbers since they can be 30 digits.
// Since we only need to compare them, string comparison for equal length
// or custom numeric comparison works.
struct BigInt {
    string val;
    bool operator<(const BigInt& other) const {
        if (val.size() != other.val.size()) return val.size() < other.val.size();
        return val < other.val;
    }
    bool operator==(const BigInt& other) const { return val == other.val; }
};

struct Identifier {
    string val;
    bool is_numeric;

    Identifier(string s) : val(s) {
        is_numeric = !s.empty() && all_of(s.begin(), s.end(), ::isdigit);
    }

    bool operator<(const Identifier& other) const {
        if (is_numeric && other.is_numeric) {
            // Numeric comparison
            if (val.size() != other.val.size()) return val.size() < other.val.size();
            return val < other.val;
        }
        if (is_numeric && !other.is_numeric) return true;
        if (!is_numeric && other.is_numeric) return false;
        return val < other.val;
    }
    bool operator==(const Identifier& other) const {
        return is_numeric == other.is_numeric && val == other.val;
    }
};

struct SemVer {
    BigInt major, minor, patch;
    vector<Identifier> prerelease;
    bool has_prerelease = false;
    int original_index;
    string raw;

    bool operator<(const SemVer& other) const {
        if (!(major == other.major)) return major < other.major;
        if (!(minor == other.minor)) return minor < other.minor;
        if (!(patch == other.patch)) return patch < other.patch;

        if (has_prerelease != other.has_prerelease) {
            return has_prerelease; // Prerelease is lower than no-prerelease
        }
        if (has_prerelease) {
            size_t len = min(prerelease.size(), other.prerelease.size());
            for (size_t i = 0; i < len; ++i) {
                if (!(prerelease[i] == other.prerelease[i])) {
                    return prerelease[i] < other.prerelease[i];
                }
            }
            if (prerelease.size() != other.prerelease.size()) {
                return prerelease.size() < other.prerelease.size();
            }
        }
        return original_index < other.original_index;
    }
};

bool isValidNumeric(const string& s) {
    if (s.empty()) return false;
    if (s.size() > 1 && s[0] == '0') return false;
    return all_of(s.begin(), s.end(), ::isdigit);
}

bool isValidId(const string& s, bool allowLeadingZero) {
    if (s.empty()) return false;
    bool all_digits = true;
    for (char c : s) {
        if (!isalnum(c) && c != '-') return false;
        if (!isdigit(c)) all_digits = false;
    }
    if (all_digits && !allowLeadingZero && s.size() > 1 && s[0] == '0') return false;
    return true;
}

vector<string> split(const string& s, char delim) {
    vector<string> res;
    string curr;
    for (char c : s) {
        if (c == delim) {
            res.push_back(curr);
            curr = "";
        } else curr += c;
    }
    res.push_back(curr);
    return res;
}

bool parseSemVer(const string& line, SemVer& sv) {
    sv.raw = line;
    string remaining = line;
    
    // Split Build
    size_t plus_pos = remaining.find('+');
    string build_part;
    if (plus_pos != string::npos) {
        build_part = remaining.substr(plus_pos + 1);
        remaining = remaining.substr(0, plus_pos);
        if (build_part.empty()) return false;
        vector<string> b_ids = split(build_part, '.');
        for (const auto& id : b_ids) if (!isValidId(id, true)) return false;
    }

    // Split Prerelease
    size_t dash_pos = remaining.find('-');
    string pre_part;
    if (dash_pos != string::npos) {
        pre_part = remaining.substr(dash_pos + 1);
        remaining = remaining.substr(0, dash_pos);
        if (pre_part.empty()) return false;
        sv.has_prerelease = true;
        vector<string> p_ids = split(pre_part, '.');
        for (const auto& id : p_ids) {
            if (!isValidId(id, false)) return false;
            sv.prerelease.emplace_back(id);
        }
    }

    // Major.Minor.Patch
    vector<string> core = split(remaining, '.');
    if (core.size() != 3) return false;
    if (!isValidNumeric(core[0]) || !isValidNumeric(core[1]) || !isValidNumeric(core[2])) return false;
    sv.major = {core[0]};
    sv.minor = {core[1]};
    sv.patch = {core[2]};

    return true;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    string line;
    vector<SemVer> valid_versions;
    int invalid_count = 0;
    int index = 0;

    while (getline(cin, line)) {
        if (line.empty()) continue;
        SemVer sv;
        sv.original_index = index++;
        if (parseSemVer(line, sv)) {
            valid_versions.push_back(sv);
        } else {
            invalid_count++;
        }
    }

    stable_sort(valid_versions.begin(), valid_versions.end(), [](const SemVer& a, const SemVer& b) {
        // Stable sort handles the original_index, but the task asks for input order for equal precedence.
        // We define < strictly by precedence rules.
        if (!(a.major == b.major)) return a.major < b.major;
        if (!(a.minor == b.minor)) return a.minor < b.minor;
        if (!(a.patch == b.patch)) return a.patch < b.patch;
        if (a.has_prerelease != b.has_prerelease) return a.has_prerelease;
        if (a.has_prerelease) {
            size_t len = min(a.prerelease.size(), b.prerelease.size());
            for (size_t i = 0; i < len; ++i) {
                if (!(a.prerelease[i] == b.prerelease[i])) return a.prerelease[i] < b.prerelease[i];
            }
            if (a.prerelease.size() != b.prerelease.size()) return a.prerelease.size() < b.prerelease.size();
        }
        return false; // Equal precedence
    });

    for (const auto& v : valid_versions) {
        cout << v.raw << "\n";
    }
    cout << "invalid " << invalid_count << endl;

    return 0;
}

