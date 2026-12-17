#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <cctype>
#include <cstdint>

// Parse a decimal string (up to 30 digits) into uint64_t, checking for leading zeros.
// Returns false if invalid.
bool parse_number(const std::string& s, uint64_t& val) {
    if (s.empty()) return false;
    // Check all characters are digits
    for (char c : s) {
        if (!std::isdigit(static_cast<unsigned char>(c))) return false;
    }
    // Leading zero check: "0" is fine, but "01", "00", etc. are not.
    if (s.size() > 1 && s[0] == '0') return false;
    
    val = 0;
    for (char c : s) {
        val = val * 10 + (c - '0');
    }
    return true;
}

// Split string by delimiter
std::vector<std::string> split(const std::string& s, char delim) {
    std::vector<std::string> result;
    size_t start = 0;
    size_t end = 0;
    while ((end = s.find(delim, start)) != std::string::npos) {
        result.push_back(s.substr(start, end - start));
        start = end + 1;
    }
    result.push_back(s.substr(start));
    return result;
}

struct VersionPart {
    bool is_numeric;
    uint64_t num_val;       // valid only if is_numeric
    std::string str_val;    // original string representation for comparison or storage
};

struct ParsedVersion {
    uint64_t major;
    uint64_t minor;
    uint64_t patch;
    bool has_prerelease;
    std::vector<VersionPart> prerelease_parts;
    // build metadata is ignored for precedence but we need to validate it exists correctly
    
    // For sorting stability and output, we keep the original line
    std::string original_line;
    int input_index;
};

// Validate a single identifier in prerelease or build section
// If is_prerelease is true, numeric identifiers cannot have leading zeros.
bool validate_identifier(const std::string& id, bool is_prerelease) {
    if (id.empty()) return false;
    
    bool all_digits = true;
    for (char c : id) {
        if (!std::isalnum(static_cast<unsigned char>(c)) && c != '-') {
            return false;
        }
        if (!std::isdigit(static_cast<unsigned char>(c))) {
            all_digits = false;
        }
    }
    
    if (all_digits && is_prerelease) {
        // Numeric identifier in prerelease must not have leading zero unless it's "0"
        if (id.size() > 1 && id[0] == '0') {
            return false;
        }
    }
    return true;
}

// Parse a version string. Returns true if valid.
bool parse_version(const std::string& line, ParsedVersion& pv) {
    // No spaces allowed anywhere
    if (line.find(' ') != std::string::npos || line.find('\t') != std::string::npos) {
        return false;
    }
    
    // Find '+' first (build metadata)
    size_t plus_pos = line.find('+');
    std::string core_and_pre;
    std::string build_str;
    
    if (plus_pos != std::string::npos) {
        core_and_pre = line.substr(0, plus_pos);
        build_str = line.substr(plus_pos + 1);
        
        // Build metadata validation
        if (build_str.empty()) return false;
        auto build_ids = split(build_str, '.');
        for (const auto& id : build_ids) {
            if (!validate_identifier(id, false)) return false;
        }
    } else {
        core_and_pre = line;
    }
    
    // Now parse core and prerelease from core_and_pre
    // Format: MAJOR.MINOR.PATCH[-PRERELEASE]
    // We need to find the hyphen that separates PATCH from PRERELEASE.
    // Note: Prerelease identifiers can contain hyphens, so we can't just split on '-'.
    // The structure is: [digits].[digits].[digits][-...]
    // So we scan for the first '-' after the third dot? Or rather, we know MAJOR.MINOR.PATCH come first.
    
    // Let's extract MAJOR.MINOR.PATCH first.
    // They are separated by dots.
    size_t dot1 = core_and_pre.find('.');
    if (dot1 == std::string::npos) return false;
    
    size_t dot2 = core_and_pre.find('.', dot1 + 1);
    if (dot2 == std::string::npos) return false;
    
    std::string major_str = core_and_pre.substr(0, dot1);
    std::string minor_str = core_and_pre.substr(dot1 + 1, dot2 - dot1 - 1);
    
    // The rest starts at dot2 + 1. It should be PATCH followed optionally by '-' and PRERELEASE.
    std::string rest = core_and_pre.substr(dot2 + 1);
    
    // Find the separator between PATCH and PRERELEASE.
    // PATCH consists of digits. PRERELEASE starts with '-'.
    // But wait, what if there is no prerelease? Then rest is just PATCH.
    // What if there is prerelease? Then rest is PATCH-PRERELEASE.
    // Since PATCH is purely digits, we can scan until we hit a non-digit.
    size_t i = 0;
    while (i < rest.size() && std::isdigit(static_cast<unsigned char>(rest[i]))) {
        i++;
    }
    
    std::string patch_str = rest.substr(0, i);
    std::string pre_str;
    
    if (i == rest.size()) {
        // No prerelease part found in rest
        // But we must ensure we didn't cut off something incorrectly. 
        // Actually, if rest ends with digits, it's just patch.
        // However, if rest was empty initially, i=0, patch_str="", which fails later.
    } else {
        // There is remaining text. It MUST start with '-' to be valid prerelease separator.
        if (rest[i] != '-') {
            return false; // Invalid character after patch digits
        }
        pre_str = rest.substr(i + 1);
        // Prerelease part must not be empty if '-' was present?
        // Spec says: [-PRERELEASE]. Usually implies if '-' is present, PRERELEASE follows.
        // Let's check: "1.0.0-" -> invalid because prerelease is empty.
        if (pre_str.empty()) return false;
    }
    
    // Validate MAJOR, MINOR, PATCH
    if (!parse_number(major_str, pv.major)) return false;
    if (!parse_number(minor_str, pv.minor)) return false;
    if (!parse_number(patch_str, pv.patch)) return false;
    
    // Validate PRERELEASE
    if (!pre_str.empty()) {
        pv.has_prerelease = true;
        auto pre_ids = split(pre_str, '.');
        for (const auto& id : pre_ids) {
            if (!validate_identifier(id, true)) return false;
            
            VersionPart vp;
            vp.str_val = id;
            
            // Determine if numeric
            bool all_digits = !id.empty();
            for (char c : id) {
                if (!std::isdigit(static_cast<unsigned char>(c))) {
                    all_digits = false;
                    break;
                }
            }
            
            if (all_digits) {
                vp.is_numeric = true;
                // We already validated leading zeros for prerelease numerics in validate_identifier
                // So safe to parse
                uint64_t val;
                parse_number(id, val); // Should succeed
                vp.num_val = val;
            } else {
                vp.is_numeric = false;
                vp.num_val = 0;
            }
            pv.prerelease_parts.push_back(vp);
        }
    } else {
        pv.has_prerelease = false;
    }
    
    return true;
}

// Compare two parsed versions according to SemVer rules
// Returns negative if a < b, positive if a > b, 0 if equal precedence
int compare_versions(const ParsedVersion& a, const ParsedVersion& b) {
    if (a.major != b.major) return (a.major < b.major) ? -1 : 1;
    if (a.minor != b.minor) return (a.minor < b.minor) ? -1 : 1;
    if (a.patch != b.patch) return (a.patch < b.patch) ? -1 : 1;
    
    // Pre-release handling
    if (a.has_prerelease && !b.has_prerelease) return -1;
    if (!a.has_prerelease && b.has_prerelease) return 1;
    if (!a.has_prerelease && !b.has_prerelease) return 0;
    
    // Both have prerelease
    size_t min_len = std::min(a.prerelease_parts.size(), b.prerelease_parts.size());
    
    for (size_t i = 0; i < min_len; ++i) {
        const VersionPart& pa = a.prerelease_parts[i];
        const VersionPart& pb = b.prerelease_parts[i];
        
        if (pa.is_numeric && pb.is_numeric) {
            if (pa.num_val != pb.num_val) {
                return (pa.num_val < pb.num_val) ? -1 : 1;
            }
        } else if (pa.is_numeric && !pb.is_numeric) {
            return -1; // Numeric is lower than alphanumeric
        } else if (!pa.is_numeric && pb.is_numeric) {
            return 1;
        } else {
            // Both alphanumeric
            if (pa.str_val != pb.str_val) {
                return (pa.str_val < pb.str_val) ? -1 : 1;
            }
        }
    }
    
    // All shared identifiers equal, fewer identifiers is lower
    if (a.prerelease_parts.size() != b.prerelease_parts.size()) {
        return (a.prerelease_parts.size() < b.prerelease_parts.size()) ? -1 : 1;
    }
    
    return 0;
}

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(nullptr);
    
    std::string line;
    std::vector<ParsedVersion> valid_versions;
    int invalid_count = 0;
    int index = 0;
    
    while (std::getline(std::cin, line)) {
        // Skip empty lines
        if (line.empty()) continue;
        
        // Remove trailing carriage return if present (Windows-style newlines)
        if (!line.empty() && line.back() == '\r') {
            line.pop_back();
        }
        
        // If line became empty after removing \r, skip? 
        // Task says "empty lines are skipped". A line with just \r is effectively empty content-wise?
        // Usually getline strips \n, leaving \r. If the file has CRLF, lines might be "\r".
        // Let's treat "\r" as empty/invalid? 
        // Strictly speaking, an empty line is length 0. 
        // If we read "\r", it's not empty. But semantically it's whitespace-only.
        // The task says: "A line is valid if it is exactly ... no other characters, no spaces".
        // So "\r" would be invalid because it contains a non-alnum/non-dot/etc character?
        // Wait, \r is ASCII 13. It's not in [0-9A-Za-z-.+]. So it would fail validation anyway.
        // But let's stick to skipping truly empty strings before parsing.
        
        if (line.empty()) continue;
        
        ParsedVersion pv;
        if (parse_version(line, pv)) {
            pv.original_line = line;
            pv.input_index = index++;
            valid_versions.push_back(pv);
        } else {
            invalid_count++;
        }
    }
    
    // Stable sort by precedence
    std::stable_sort(valid_versions.begin(), valid_versions.end(), 
        [](const ParsedVersion& a, const ParsedVersion& b) {
            return compare_versions(a, b) < 0;
        });
    
    for (const auto& v : valid_versions) {
        std::cout << v.original_line << "\n";
    }
    
    std::cout << "invalid " << invalid_count << "\n";
    
    return 0;
}
