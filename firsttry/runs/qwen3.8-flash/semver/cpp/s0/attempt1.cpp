#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <cctype>
#include <sstream>
#include <regex>

using namespace std;

struct VersionPart {
    bool isNumeric;
    string strVal; // for non-numeric comparison (ASCII)
    vector<int> digits; // for numeric comparison, stored as individual digits or big number representation
};

struct SemVer {
    string originalLine;
    int inputOrder;
    
    // Parsed components
    vector<VersionPart> majorParts; // Each part represents a digit group? No, we need to compare numerically.
    // Actually, MAJOR.MINOR.PATCH are integers up to 30 digits. We can store them as strings and compare numerically by length then lexically.
    string majorStr;
    string minorStr;
    string patchStr;
    
    bool hasPreRelease;
    vector<VersionPart> preReleaseIds;
    
    bool hasBuild;
    string buildStr;
    
    bool valid;
};

// Compare two numeric strings representing non-negative integers without leading zeros (except "0")
// Returns -1 if a < b, 0 if a == b, 1 if a > b
int compareNumericStrings(const string& a, const string& b) {
    if (a.length() != b.length()) {
        return a.length() < b.length() ? -1 : 1;
    }
    if (a == b) return 0;
    return a < b ? -1 : 1;
}

// Check if a string is a valid numeric identifier (no leading zeros unless it's just "0")
bool isValidNumericIdentifier(const string& s) {
    if (s.empty()) return false;
    for (char c : s) {
        if (!isdigit(c)) return false;
    }
    if (s.length() > 1 && s[0] == '0') return false;
    return true;
}

// Parse the version string. Returns a SemVer struct with validity flag set.
SemVer parseVersion(const string& line, int order) {
    SemVer sv;
    sv.originalLine = line;
    sv.inputOrder = order;
    sv.valid = false;
    sv.hasPreRelease = false;
    sv.hasBuild = false;
    
    if (line.empty()) {
        // Empty lines are skipped in main, but if called here, mark invalid? 
        // The problem says empty lines are skipped, so they shouldn't be counted as invalid.
        // We handle skipping in main. This function assumes non-empty line passed for validation.
        return sv;
    }
    
    // Split into core, prerelease, build
    // Format: MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
    
    size_t plusPos = line.find('+');
    string coreAndPre;
    string buildPart;
    
    if (plusPos != string::npos) {
        coreAndPre = line.substr(0, plusPos);
        buildPart = line.substr(plusPos + 1);
        
        // Validate build identifiers
        if (buildPart.empty()) return sv; // Build must have at least one identifier
        
        stringstream ss(buildPart);
        string id;
        while (getline(ss, id, '.')) {
            if (id.empty()) return sv;
            for (char c : id) {
                if (!isalnum(c) && c != '-') return sv;
            }
        }
        sv.hasBuild = true;
        sv.buildStr = buildPart;
    } else {
        coreAndPre = line;
    }
    
    // Now split coreAndPre into core and prerelease
    size_t dashPos = coreAndPre.find('-');
    string corePart;
    string preReleasePart;
    
    if (dashPos != string::npos) {
        corePart = coreAndPre.substr(0, dashPos);
        preReleasePart = coreAndPre.substr(dashPos + 1);
        
        // Prerelease must have at least one identifier
        if (preReleasePart.empty()) return sv;
        
        stringstream ss(preReleasePart);
        string id;
        bool firstId = true;
        while (getline(ss, id, '.')) {
            if (id.empty()) return sv;
            
            // Validate characters in identifier
            for (char c : id) {
                if (!isalnum(c) && c != '-') return sv;
            }
            
            VersionPart vp;
            // Check if purely numeric
            bool allDigits = true;
            for (char c : id) {
                if (!isdigit(c)) {
                    allDigits = false;
                    break;
                }
            }
            
            if (allDigits) {
                if (!isValidNumericIdentifier(id)) return sv;
                vp.isNumeric = true;
                vp.strVal = id;
                vp.digits.clear(); // Not used directly, we use strVal for comparison logic via helper
            } else {
                vp.isNumeric = false;
                vp.strVal = id;
            }
            sv.preReleaseIds.push_back(vp);
        }
        sv.hasPreRelease = true;
    } else {
        corePart = coreAndPre;
    }
    
    // Validate core part: MAJOR.MINOR.PATCH
    stringstream cs(corePart);
    string majorS, minorS, patchS;
    
    if (!getline(cs, majorS, '.')) return sv;
    if (!getline(cs, minorS, '.')) return sv;
    if (!getline(cs, patchS, '.')) return sv;
    
    // Ensure there are no more dots in core part
    string extra;
    if (getline(cs, extra, '.')) return sv; // Too many parts
    
    // Validate each numeric component
    if (!isValidNumericIdentifier(majorS)) return sv;
    if (!isValidNumericIdentifier(minorS)) return sv;
    if (!isValidNumericIdentifier(patchS)) return sv;
    
    sv.majorStr = majorS;
    sv.minorStr = minorS;
    sv.patchStr = patchS;
    sv.valid = true;
    
    return sv;
}

// Compare two prerelease identifier lists
// Returns -1 if a < b, 0 if equal, 1 if a > b
int comparePrerelease(const vector<VersionPart>& a, const vector<VersionPart>& b) {
    size_t minLen = min(a.size(), b.size());
    for (size_t i = 0; i < minLen; ++i) {
        const VersionPart& pa = a[i];
        const VersionPart& pb = b[i];
        
        if (pa.isNumeric && pb.isNumeric) {
            int cmp = compareNumericStrings(pa.strVal, pb.strVal);
            if (cmp != 0) return cmp;
        } else if (pa.isNumeric && !pb.isNumeric) {
            // Numeric identifiers always have lower precedence than non-numeric
            return -1;
        } else if (!pa.isNumeric && pb.isNumeric) {
            return 1;
        } else {
            // Both non-numeric, ASCII order
            if (pa.strVal < pb.strVal) return -1;
            if (pa.strVal > pb.strVal) return 1;
        }
    }
    
    // If all shared identifiers are equal, the one with fewer identifiers is lower
    if (a.size() < b.size()) return -1;
    if (a.size() > b.size()) return 1;
    return 0;
}

// Full comparison of two SemVer objects based on precedence rules
// Returns true if v1 < v2
bool semVerLess(const SemVer& v1, const SemVer& v2) {
    // Compare MAJOR
    int cmpMajor = compareNumericStrings(v1.majorStr, v2.majorStr);
    if (cmpMajor != 0) return cmpMajor < 0;
    
    // Compare MINOR
    int cmpMinor = compareNumericStrings(v1.minorStr, v2.minorStr);
    if (cmpMinor != 0) return cmpMinor < 0;
    
    // Compare PATCH
    int cmpPatch = compareNumericStrings(v1.patchStr, v2.patchStr);
    if (cmpPatch != 0) return cmpPatch < 0;
    
    // Pre-release handling
    // A version with a prerelease is lower than one without
    if (v1.hasPreRelease && !v2.hasPreRelease) return true;
    if (!v1.hasPreRelease && v2.hasPreRelease) return false;
    
    // If both have prereleases, compare them
    if (v1.hasPreRelease && v2.hasPreRelease) {
        int cmpPre = comparePrerelease(v1.preReleaseIds, v2.preReleaseIds);
        if (cmpPre != 0) return cmpPre < 0;
    }
    
    // Equal precedence, stable sort keeps input order
    return false;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    
    vector<SemVer> validVersions;
    int invalidCount = 0;
    string line;
    int order = 0;
    
    while (getline(cin, line)) {
        // Skip empty lines
        if (line.empty()) {
            continue;
        }
        
        SemVer sv = parseVersion(line, order++);
        
        if (sv.valid) {
            validVersions.push_back(sv);
        } else {
            invalidCount++;
        }
    }
    
    // Stable sort by precedence
    // Since we want to preserve input order for equal precedence, we can use stable_sort
    // and define comparator that returns true only if strictly less.
    stable_sort(validVersions.begin(), validVersions.end(), [](const SemVer& a, const SemVer& b) {
        return semVerLess(a, b);
    });
    
    // Output valid versions
    for (const auto& v : validVersions) {
        cout << v.originalLine << "\n";
    }
    
    cout << "invalid " << invalidCount << "\n";
    
    return 0;
}
