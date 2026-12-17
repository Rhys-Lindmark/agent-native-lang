#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <numeric>
#include <cstdlib>
#include <cmath>
#include <climits>
#include <functional>

using namespace std;

bool is_valid_integer_line(const string& line, long long& value) {
    // Check if line is empty (should be skipped by caller, but just in case)
    if (line.empty()) {
        return false; // Not an integer, but caller should skip empty lines
    }
    
    size_t start = 0;
    bool negative = false;
    
    // Check for optional '-' at the beginning
    if (line[0] == '-') {
        negative = true;
        start = 1;
    }
    
    // Must have at least one digit after optional '-'
    if (start >= line.size()) {
        return false;
    }
    
    // All remaining characters must be digits
    for (size_t i = start; i < line.size(); ++i) {
        if (!isdigit(static_cast<unsigned char>(line[i]))) {
            return false;
        }
    }
    
    // Parse the number
    // We need to handle values from -1000000000 to 1000000000
    // Use long long to avoid overflow during parsing
    
    long long num = 0;
    for (size_t i = start; i < line.size(); ++i) {
        int digit = line[i] - '0';
        // Check for potential overflow before multiplying/adding
        // Max absolute value is 1000000000
        if (num > 1000000000LL / 10) {
            return false;
        }
        num = num * 10 + digit;
        if (num > 1000000000LL) {
            return false;
        }
    }
    
    if (negative) {
        num = -num;
    }
    
    // Final range check
    if (num < -1000000000LL || num > 1000000000LL) {
        return false;
    }
    
    value = num;
    return true;
}

long long gcd(long long a, long long b) {
    a = abs(a);
    b = abs(b);
    while (b != 0) {
        long long t = b;
        b = a % b;
        a = t;
    }
    return a;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(nullptr);
    
    vector<long long> integers;
    string line;
    int line_number = 0;
    
    while (getline(cin, line)) {
        line_number++;
        
        // Skip empty lines
        if (line.empty()) {
            continue;
        }
        
        long long value;
        if (!is_valid_integer_line(line, value)) {
            cout << "ERR " << line_number << "\n";
            return 0;
        }
        
        integers.push_back(value);
    }
    
    if (integers.empty()) {
        cout << "EMPTY\n";
        return 0;
    }
    
    // Compute sum
    long long sum = 0;
    for (long long v : integers) {
        sum += v;
    }
    
    // Compute min and max
    long long min_val = *min_element(integers.begin(), integers.end());
    long long max_val = *max_element(integers.begin(), integers.end());
    
    // Compute median (lower median)
    vector<long long> sorted_ints = integers;
    sort(sorted_ints.begin(), sorted_ints.end());
    int n = static_cast<int>(sorted_ints.size());
    int median_index = (n - 1) / 2;
    long long median_val = sorted_ints[median_index];
    
    // Compute mean as reduced fraction
    // Mean = sum / n
    long long p = sum;
    long long q = n;
    
    // Handle sign: ensure q >= 1, sign goes on p
    if (q < 0) {
        p = -p;
        q = -q;
    }
    
    // Reduce the fraction
    if (p == 0) {
        q = 1;
    } else {
        long long g = gcd(p, q);
        p /= g;
        q /= g;
    }
    
    // Output results
    cout << "sum " << sum << "\n";
    cout << "min " << min_val << " max " << max_val << "\n";
    cout << "median " << median_val << "\n";
    cout << "mean " << p << "/" << q << "\n";
    
    return 0;
}
