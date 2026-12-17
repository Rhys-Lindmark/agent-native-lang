#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <cctype>
#include <sstream>

struct Version {
    std::string original;
    std::string major;
    std::string minor;
    std::string patch;
    std::vector<std::string> prerelease;
    std::string build;
    size_t index; // for stable sort

    bool is_valid = true;
};

bool is_numeric_identifier(const std::string &id) {
    if (id.empty()) return false;
    for (char c : id) {
        if (!isdigit(c)) return false;
    }
    return true;
}

std::string normalize_numeric_identifier(const std::string &id) {
    // Convert to number and back to string to remove leading zeros
    try {
        size_t pos;
        unsigned long long num = std::stoull(id, &pos);
        if (pos != id.size()) return id; // invalid numeric format
        return std::to_string(num);
    } catch (...) {
        return id;
    }
}

bool compare_precedence(const Version &a, const Version &b) {
    // Compare major, minor, patch numerically
    auto cmp_num = [](const std::string &s1, const std::string &s2) {
        if (s1.size() != s2.size()) return s1.size() < s2.size();
        return s1 < s2;
    };

    if (cmp_num(a.major, b.major)) return true;
    if (cmp_num(b.major, a.major)) return false;

    if (cmp_num(a.minor, b.minor)) return true;
    if (cmp_num(b.minor, a.minor)) return false;

    if (cmp_num(a.patch, b.patch)) return true;
    if (cmp_num(b.patch, a.patch)) return false;

    // Same numeric parts, check prerelease
    bool a_has_prerelease = !a.prerelease.empty();
    bool b_has_prerelease = !b.prerelease.empty();

    if (!a_has_prerelease && b_has_prerelease) return false;
    if (a_has_prerelease && !b_has_prerelease) return true;
    if (!a_has_prerelease && !b_has_prerelease) return a.index < b.index;

    // Both have prerelease, compare identifier by identifier
    size_t min_len = std::min(a.prerelease.size(), b.prerelease.size());
    for (size_t i = 0; i < min_len; i++) {
        const auto &id_a = a.prerelease[i];
        const auto &id_b = b.prerelease[i];

        bool a_num = is_numeric_identifier(id_a);
        bool b_num = is_numeric_identifier(id_b);

        if (a_num && b_num) {
            // Both numeric: compare numerically
            auto num_a = normalize_numeric_identifier(id_a);
            auto num_b = normalize_numeric_identifier(id_b);
            if (num_a != num_b) {
                return num_a < num_b;
            }
        } else if (a_num) {
            // Only a is numeric: numeric < non-numeric
            return true;
        } else if (b_num) {
            // Only b is numeric: numeric < non-numeric
            return false;
        } else {
            // Both non-numeric: compare ASCII
            if (id_a != id_b) {
                return id_a < id_b;
            }
        }
    }

    // Shared identifiers equal, compare length
    if (a.prerelease.size() != b.prerelease.size()) {
        return a.prerelease.size() < b.prerelease.size();
    }

    return false;
}

bool parse_version(const std::string &line, Version &version, size_t index) {
    version.original = line;
    version.index = index;
    version.is_valid = false;

    size_t pos = 0;
    size_t dot1 = line.find('.');
    if (dot1 == std::string::npos) return false;

    version.major = line.substr(0, dot1);
    if (version.major.empty() || (version.major.size() > 1 && version.major[0] == '0')) {
        return false;
    }
    for (char c : version.major) {
        if (!isdigit(c)) return false;
    }

    size_t dot2 = line.find('.', dot1 + 1);
    if (dot2 == std::string::npos) return false;

    version.minor = line.substr(dot1 + 1, dot2 - dot1 - 1);
    if (version.minor.empty() || (version.minor.size() > 1 && version.minor[0] == '0')) {
        return false;
    }
    for (char c : version.minor) {
        if (!isdigit(c)) return false;
    }

    size_t dash = line.find('-', dot2 + 1);
    size_t plus = line.find('+', dot2 + 1);

    if (dash != std::string::npos && plus != std::string::npos && dash > plus) {
        return false; // dash after plus is invalid
    }

    size_t end_patch = std::min(dash, plus);
    if (end_patch == std::string::npos) end_patch = line.size();

    version.patch = line.substr(dot2 + 1, end_patch - dot2 - 1);
    if (version.patch.empty() || (version.patch.size() > 1 && version.patch[0] == '0')) {
        return false;
    }
    for (char c : version.patch) {
        if (!isdigit(c)) return false;
    }

    // Parse prerelease
    if (dash != std::string::npos) {
        size_t prerelease_end = (plus != std::string::npos) ? plus : line.size();
        std::string prerelease_str = line.substr(dash + 1, prerelease_end - dash - 1);

        std::stringstream ss(prerelease_str);
        std::string id;
        version.prerelease.clear();

        while (std::getline(ss, id, '.')) {
            if (id.empty()) return false;
            if (is_numeric_identifier(id)) {
                if (id.size() > 1 && id[0] == '0') return false;
            }
            for (char c : id) {
                if (!isalnum(c) && c != '-') return false;
            }
            version.prerelease.push_back(id);
        }
    }

    // Parse build (ignored for precedence)
    if (plus != std::string::npos) {
        version.build = line.substr(plus + 1);
        // Validate build identifiers (no leading zeros check)
        std::stringstream ss(version.build);
        std::string id;
        while (std::getline(ss, id, '.')) {
            if (id.empty()) return false;
            for (char c : id) {
                if (!isalnum(c) && c != '-') return false;
            }
        }
    }

    version.is_valid = true;
    return true;
}

int main() {
    std::vector<Version> versions;
    std::vector<std::string> invalid_lines;
    std::string line;
    size_t index = 0;

    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        Version version;
        if (!parse_version(line, version, index++)) {
            invalid_lines.push_back(line);
        } else {
            versions.push_back(version);
        }
    }

    // Stable sort by precedence
    std::stable_sort(versions.begin(), versions.end(), [](const Version &a, const Version &b) {
        return compare_precedence(a, b);
    });

    // Output valid versions
    for (const auto &v : versions) {
        std::cout << v.original << '\n';
    }

    // Output invalid count
    std::cout << "invalid " << invalid_lines.size() << '\n';

    return 0;
}
