#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <cstdlib>
#include <cmath>
#include <climits>

using namespace std;

bool isValidIntegerLine(const string& line, long long& value) {
    // Empty lines are handled separately (skipped), so this function is only called for non-empty lines.
    // Check format: optional '-' followed by one or more decimal digits, no other characters.
    
    if (line.empty()) return false; // Should not happen as we skip empty lines before calling
    
    size_t i = 0;
    bool negative = false;
    
    if (line[0] == '-') {
        negative = true;
        i = 1;
    }
    
    // Must have at least one digit after optional minus
    if (i >= line.size()) return false;
    
    // All remaining characters must be digits
    for (size_t j = i; j < line.size(); ++j) {
        if (line[j] < '0' || line[j] > '9') return false;
    }
    
    // Parse the number
    // We need to handle up to 1000000000 in absolute value
    // Use long long to avoid overflow during parsing
    
    long long num = 0;
    for (size_t j = i; j < line.size(); ++j) {
        int digit = line[j] - '0';
        // Check for potential overflow before multiplying
        if (num > 1000000000LL / 10) return false;
        num *= 10;
        if (num > 1000000000LL - digit) return false;
        num += digit;
    }
    
    if (negative) {
        num = -num;
    }
    
    // Range check: -1000000000 <= v <= 1000000000
    if (num < -1000000000LL || num > 1000000000LL) return false;
    
    value = num;
    return true;
}

long long gcd(long long a, long long b) {
    a = llabs(a);
    b = llabs(b);
    while (b != 0) {
        long long t = b;
        b = a % b;
        a = t;
    }
    return a;
}

int main() {
    vector<long long> integers;
    string line;
    int lineNumber = 0;
    
    while (getline(cin, line)) {
        lineNumber++;
        
        // Skip empty lines
        if (line.empty()) {
            continue;
        }
        
        long long value;
        if (!isValidIntegerLine(line, value)) {
            cout << "ERR " << lineNumber << endl;
            return 0;
        }
        
        integers.push_back(value);
    }
    
    // Also handle case where last line might not have newline but getline still reads it
    // getline returns false on EOF, but if there's data without trailing newline, it still reads it.
    // So we're good.
    
    if (integers.empty()) {
        cout << "EMPTY" << endl;
        return 0;
    }
    
    // Compute sum
    long long sum = 0;
    for (long long v : integers) {
        sum += v;
    }
    
    // Compute min and max
    long long minVal = integers[0];
    long long maxVal = integers[0];
    for (long long v : integers) {
        if (v < minVal) minVal = v;
        if (v > maxVal) maxVal = v;
    }
    
    // Sort for median
    vector<long long> sortedInts = integers;
    sort(sortedInts.begin(), sortedInts.end());
    
    // Lower median: index (count - 1) / 2
    int count = static_cast<int>(sortedInts.size());
    int medianIndex = (count - 1) / 2;
    long long median = sortedInts[medianIndex];
    
    // Mean as reduced fraction: sum / count
    long long numerator = sum;
    long long denominator = count;
    
    // Reduce the fraction
    long long g = gcd(numerator, denominator);
    if (g != 0) {
        numerator /= g;
        denominator /= g;
    }
    
    // Ensure sign is on numerator, denominator positive
    if (denominator < 0) {
        numerator = -numerator;
        denominator = -denominator;
    }
    
    cout << "sum " << sum << endl;
    cout << "min " << minVal << " max " << maxVal << endl;
    cout << "median " << median << endl;
    cout << "mean " << numerator << "/" << denominator << endl;
    
    return 0;
}
