#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <cctype>
#include <compare>

struct Version {
    std::string raw;
    std::string major, minor, patch;
    std::vector<std::string> prerelease;
    bool hasPrerelease = false;
    size_t index;
};

// Compare numeric strings without leading zeros (both valid, no leading zeros except "0")
int cmpNumeric(const std::string& a, const std::string& b) {
    if (a.size() != b.size()) return a.size() < b.size() ? -1 : 1;
    if (a < b) return -1;
    if (a > b) return 1;
    return 0;
}

bool isNumeric(const std::string& s) {
    for (char c : s) if (!std::isdigit((unsigned char)c)) return false;
    return true;
}

int cmpPrereleaseId(const std::string& a, const std::string& b) {
    bool na = isNumeric(a), nb = isNumeric(b);
    if (na && nb) return cmpNumeric(a, b);
    if (na && !nb) return -1;
    if (!na && nb) return 1;
    if (a < b) return -1;
    if (a > b) return 1;
    return 0;
}

int cmpPrerelease(const std::vector<std::string>& a, const std::vector<std::string>& b) {
    size_t n = std::min(a.size(), b.size());
    for (size_t i = 0; i < n; i++) {
        int c = cmpPrereleaseId(a[i], b[i]);
        if (c != 0) return c;
    }
    if (a.size() < b.size()) return -1;
    if (a.size() > b.size()) return 1;
    return 0;
}

int cmpVersion(const Version& a, const Version& b) {
    int c;
    c = cmpNumeric(a.major, b.major); if (c) return c;
    c = cmpNumeric(a.minor, b.minor); if (c) return c;
    c = cmpNumeric(a.patch, b.patch); if (c) return c;
    if (a.hasPrerelease && !b.hasPrerelease) return -1;
    if (!a.hasPrerelease && b.hasPrerelease) return 1;
    if (!a.hasPrerelease && !b.hasPrerelease) return 0;
    return cmpPrerelease(a.prerelease, b.prerelease);
}

bool isDigit(char c) { return c >= '0' && c <= '9'; }
bool isAlphaNumDash(char c) {
    return isDigit(c) || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '-';
}

bool parseNumericPart(const std::string& s, size_t& pos, std::string& out) {
    size_t start = pos;
    while (pos < s.size() && isDigit(s[pos])) pos++;
    if (pos == start) return false;
    out = s.substr(start, pos - start);
    if (out.size() > 1 && out[0] == '0') return false;
    return true;
}

bool parseIdentifiers(const std::string& s, size_t& pos, std::vector<std::string>& out, bool prerelease) {
    while (true) {
        size_t start = pos;
        while (pos < s.size() && isAlphaNumDash(s[pos])) pos++;
        if (pos == start) return false;
        std::string id = s.substr(start, pos - start);
        if (prerelease && isNumeric(id) && id.size() > 1 && id[0] == '0') return false;
        out.push_back(id);
        if (pos < s.size() && s[pos] == '.') {
            pos++;
            continue;
        }
        break;
    }
    return true;
}

bool parseVersion(const std::string& line, Version& v) {
    v.raw = line;
    v.hasPrerelease = false;
    v.prerelease.clear();
    size_t pos = 0;
    if (!parseNumericPart(line, pos, v.major)) return false;
    if (pos >= line.size() || line[pos] != '.') return false;
    pos++;
    if (!parseNumericPart(line, pos, v.minor)) return false;
    if (pos >= line.size() || line[pos] != '.') return false;
    pos++;
    if (!parseNumericPart(line, pos, v.patch)) return false;
    if (pos < line.size() && line[pos] == '-') {
        pos++;
        v.hasPrerelease = true;
        if (!parseIdentifiers(line, pos, v.prerelease, true)) return false;
    }
    if (pos < line.size() && line[pos] == '+') {
        pos++;
        std::vector<std::string> build;
        if (!parseIdentifiers(line, pos, build, false)) return false;
    }
    if (pos != line.size()) return false;
    return true;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::vector<Version> valid;
    long long invalid = 0;
    std::string line;
    size_t idx = 0;
    while (std::getline(std::cin, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) continue;
        Version v;
        if (parseVersion(line, v)) {
            v.index = idx++;
            valid.push_back(std::move(v));
        } else {
            invalid++;
        }
    }
    std::stable_sort(valid.begin(), valid.end(), [](const Version& a, const Version& b) {
        return cmpVersion(a, b) < 0;
    });
    for (auto& v : valid) std::cout << v.raw << '\n';
    std::cout << "invalid " << invalid << '\n';
    return 0;
}
