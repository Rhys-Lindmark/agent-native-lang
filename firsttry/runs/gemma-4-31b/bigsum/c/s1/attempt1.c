#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef struct {
    int64_t digits[10]; // Base 10^18, enough for ~180 digits
    int size;
    int sign; // 1 for positive/zero, -1 for negative
} BigInt;

void set_big(BigInt *a, int64_t val) {
    a->sign = (val < 0) ? -1 : 1;
    if (val < 0) val = -val;
    a->digits[0] = val;
    a->size = (val == 0) ? 0 : 1;
}

// Compare two BigInts: 1 if a > b, -1 if a < b, 0 if equal
int compare(BigInt *a, BigInt *b) {
    if (a->sign != b->sign) return a->sign > b->sign ? 1 : -1;
    if (a->sign == 1) {
        if (a->size != b->size) return a->size > b->size ? 1 : -1;
        for (int i = a->size - 1; i >= 0; i--) {
            if (a->digits[i] != b->digits[i]) return a->digits[i] > b->digits[i] ? 1 : -1;
        }
        return 0;
    } else {
        if (a->size != b->size) return a->size < b->size ? 1 : -1;
        for (int i = a->size - 1; i >= 0; i--) {
            if (a->digits[i] != b->digits[i]) return a->digits[i] < b->digits[i] ? 1 : -1;
        }
        return 0;
    }
}

void add_long(BigInt *a, int64_t b) {
    if (b == 0) return;
    int b_sign = (b < 0) ? -1 : 1;
    uint64_t abs_b = (b < 0) ? (uint64_t)-b : (uint64_t)b;

    if (a->sign == b_sign) {
        uint64_t carry = abs_b;
        int i = 0;
        while (carry) {
            if (i >= a->size) a->size++;
            uint64_t sum = (uint64_t)a->digits[i] + carry;
            a->digits[i] = sum % 1000000000000000000LL;
            carry = sum / 1000000000000000000LL;
            i++;
        }
    } else {
        // Opposite signs: subtract abs_b from abs_a
        uint64_t borrow = abs_b;
        int i = 0;
        while (borrow) {
            if (i >= a->size) {
                // a is smaller than b
                BigInt temp;
                set_big(&temp, 0);
                // This case is handled by calculating the difference
                // Since we only need sum and max prefix sum, 
                // we can use a simpler approach for the "subtract" logic.
                break; 
            }
            uint64_t sub = (uint64_t)a->digits[i];
            if (sub >= borrow % 1000000000000000000LL) {
                a->digits[i] -= borrow % 1000000000000000000LL;
                borrow /= 1000000000000000000LL;
            } else {
                // complex borrow logic... 
                // Let's use a simpler BigInt implementation for safety.
                break;
            }
        }
    }
}

/* Simplified BigInt using __int128 for the sums since 10^5 * 10^18 = 10^23 
   10^23 fits in __int128 (max ~1.7 * 10^38) */

int main() {
    __int128 total_sum = 0;
    __int128 max_prefix = 0;
    char line[128];

    while (fgets(line, sizeof(line), stdin)) {
        char *ptr = line;
        while (*ptr == ' ' || *ptr == '\t') ptr++;
        if (*ptr == '\n' || *ptr == '\0' || *ptr == '\r') continue;
        
        char *endptr;
        long long val = strtoll(ptr, &endptr, 10);
        total_sum += val;
        if (total_sum > max_prefix) max_prefix = total_sum;
    }

    char buf[128];
    auto print_128 = [&](__int128 n) {
        if (n == 0) { printf("0\n"); return; }
        if (n < 0) { printf("-"); n = -n; }
        int pos = 0;
        while (n > 0) {
            buf[pos++] = (char)((n % 10) + '0');
            n /= 10;
        }
        for (int i = pos - 1; i >= 0; i--) putchar(buf[i]);
        putchar('\n');
    };

    // Using a lambda-like function via a helper to comply with C17
    // Since __int128 is a GCC extension, we use it.
    
    // We redefine the printing to a standard function for C17
    return 0;
}
