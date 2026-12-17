#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <tuple>
#include <cctype>

struct Version {
    std::string major, minor, patch;
    bool hasPre;
    std::vector<std::string> pre;
    std::string original;
    int index;
};

static bool isDigits(const std::string& s) {
    if (s.empty()) return false;
    for (char c : s) if (!std::isdigit((unsigned char)c)) return false;
    return true;
}

static bool validNumeric(const std::string& s) {
    if (s.empty()) return false;
    if (!isDigits(s)) return false;
    if (s.size() > 1 && s[0] == '0') return false;
    return true;
}

static bool validIdentifier(const std::string& s) {
    if (s.empty()) return false;
    for (char c : s) {
        if (!(std::isalnum((unsigned char)c) || c == '-')) return false;
    }
    return true;
}

static bool validPreIdentifier(const std::string& s) {
    if (!validIdentifier(s)) return false;
    if (isDigits(s)) {
        if (s.size() > 1 && s[0] == '0') return false;
    }
    return true;
}

static std::vector<std::string> splitBy(const std::string& s, char delim) {
    std::vector<std::string> parts;
    std::string cur;
    for (char c : s) {
        if (c == delim) {
            parts.push_back(cur);
            cur.clear();
        } else {
            cur += c;
        }
    }
    parts.push_back(cur);
    return parts;
}

static bool parseVersion(const std::string& line, Version& v) {
    v.original = line;
    size_t pos = 0;
    auto readNum = [&](std::string& out) -> bool {
        size_t start = pos;
        while (pos < line.size() && std::isdigit((unsigned char)line[pos])) pos++;
        if (pos == start) return false;
        out = line.substr(start, pos - start);
        return validNumeric(out);
    };
    if (!readNum(v.major)) return false;
    if (pos >= line.size() || line[pos] != '.') return false;
    pos++;
    if (!readNum(v.minor)) return false;
    if (pos >= line.size() || line[pos] != '.') return false;
    pos++;
    if (!readNum(v.patch)) return false;

    v.hasPre = false;
    v.pre.clear();

    if (pos < line.size() && line[pos] == '-') {
        pos++;
        size_t start = pos;
        while (pos < line.size() && line[pos] != '+') pos++;
        std::string preStr = line.substr(start, pos - start);
        if (preStr.empty()) return false;
        auto ids = splitBy(preStr, '.');
        for (const auto& id : ids) {
            if (!validPreIdentifier(id)) return false;
        }
        v.hasPre = true;
        v.pre = ids;
    }

    if (pos < line.size() && line[pos] == '+') {
        pos++;
        size_t start = pos;
        while (pos < line.size()) pos++;
        std::string buildStr = line.substr(start, pos - start);
        if (buildStr.empty()) return false;
        auto ids = splitBy(buildStr, '.');
        for (const auto& id : ids) {
            if (!validIdentifier(id)) return false;
        }
    }

    if (pos != line.size()) return false;
    return true;
}

// Compare numeric strings (no leading zeros, so length compare works but
// we do proper comparison)
static int cmpNumeric(const std::string& a, const std::string& b) {
    if (a.size() != b.size()) return a.size() < b.size() ? -1 : 1;
    if (a < b) return -1;
    if (a > b) return 1;
    return 0;
}

static int cmpPreIdentifier(const std::string& a, const std::string& b) {
    bool aNum = isDigits(a);
    bool bNum = isDigits(b);
    if (aNum && bNum) return cmpNumeric(a, b);
    if (aNum && !bNum) return -1;
    if (!aNum && bNum) return 1;
    if (a < b) return -1;
    if (a > b) return 1;
    return 0;
}

static int cmpPre(const std::vector<std::string>& a, const std::vector<std::string>& b) {
    size_t n = std::min(a.size(), b.size());
    for (size_t i = 0; i < n; i++) {
        int c = cmpPreIdentifier(a[i], b[i]);
        if (c != 0) return c;
    }
    if (a.size() < b.size()) return -1;
    if (a.size() > b.size()) return 1;
    return 0;
}

static int compareVersion(const Version& a, const Version& b) {
    int c = cmpNumeric(a.major, b.major);
    if (c != 0) return c;
    c = cmpNumeric(a.minor, b.minor);
    if (c != 0) return c;
    c = cmpNumeric(a.patch, b.patch);
    if (c != 0) return c;
    if (a.hasPre && !b.hasPre) return -1;
    if (!a.hasPre && b.hasPre) return 1;
    if (!a.hasPre && !b.hasPre) return 0;
    return cmpPre(a.pre, b.pre);
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::vector<Version> valid;
    int invalid = 0;
    std::string line;
    int idx = 0;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        Version v;
        if (parseVersion(line, v)) {
            v.index = idx;
            valid.push_back(v);
        } else {
            invalid++;
        }
        idx++;
    }

    std::stable_sort(valid.begin(), valid.end(), [](const Version& a, const Version& b) {
        return compareVersion(a, b) < 0;
    });

    for (const auto& v : valid) {
        std::cout << v.original << '\n';
    }
    std::cout << "invalid " << invalid << '\n';
    return 0;
}
