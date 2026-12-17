#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

/* 
 * We need to handle integers up to 10^18, and sums that can exceed 64 bits.
 * Since we are limited to standard library and POSIX, and cannot use external big integer libraries,
 * we must implement basic big integer arithmetic or use a clever trick.
 * However, the problem states |x| <= 10^18 and at most 100000 numbers.
 * The maximum absolute sum is 100000 * 10^18 = 10^23.
 * This fits within ~77 bits. __int128 supports up to ~127 bits (signed: -2^127 to 2^127-1).
 * 2^127 is approx 1.7e38. So __int128 is sufficient for exact arithmetic here.
 */

typedef __int128 int128_t;

void print_int128(int128_t n) {
    if (n == 0) {
        printf("0");
        return;
    }
    
    char buf[50]; // Enough for 128-bit integer string representation
    int pos = 0;
    int negative = 0;
    
    if (n < 0) {
        negative = 1;
        // Handle minimum value carefully? 
        // For __int128, negating the minimum might overflow in some implementations, 
        // but usually GCC handles it as unsigned wrap-around or similar.
        // Safer approach: convert to unsigned magnitude.
        unsigned __int128 un = -(unsigned __int128)n;
        
        while (un > 0) {
            buf[pos++] = '0' + (int)(un % 10);
            un /= 10;
        }
    } else {
        unsigned __int128 un = (unsigned __int128)n;
        while (un > 0) {
            buf[pos++] = '0' + (int)(un % 10);
            un /= 10;
        }
    }
    
    if (negative) {
        putchar('-');
    }
    
    // Reverse buffer
    for (int i = pos - 1; i >= 0; i--) {
        putchar(buf[i]);
    }
}

int parse_int128(const char *str, int128_t *result) {
    int sign = 1;
    const char *p = str;
    
    // Skip leading whitespace just in case, though getline keeps it minimal
    while (*p && isspace((unsigned char)*p)) p++;
    
    if (*p == '-') {
        sign = -1;
        p++;
    } else if (*p == '+') {
        p++;
    }
    
    if (!*p || !isdigit((unsigned char)*p)) {
        return -1; // Invalid
    }
    
    int128_t val = 0;
    while (*p && isdigit((unsigned char)*p)) {
        int digit = *p - '0';
        // Check for potential overflow before multiplying/adding?
        // Given constraints, intermediate values fit in int128 easily.
        val = val * 10 + digit;
        p++;
    }
    
    // If there are trailing non-whitespace characters, it's invalid
    while (*p && isspace((unsigned char)*p)) p++;
    if (*p != '\0') {
        return -1;
    }
    
    *result = (sign == -1) ? -val : val;
    return 0;
}

int main() {
    char *line = NULL;
    size_t len = 0;
    ssize_t read;
    
    int128_t total_sum = 0;
    int128_t current_prefix = 0;
    int128_t max_prefix = 0; // Empty prefix counts as 0
    
    while ((read = getline(&line, &len, stdin)) != -1) {
        // Check if line is blank (only newline or empty)
        // getline includes the newline character.
        // A blank line would be "\n" or potentially "" if EOF without newline?
        // Task says "ignore blank lines".
        
        // Trim whitespace from start/end for checking blankness and parsing
        char *start = line;
        char *end = line + strlen(line) - 1;
        
        while (start <= end && isspace((unsigned char)*start)) start++;
        while (end >= start && isspace((unsigned char)*end)) end--;
        
        if (start > end) {
            // Blank line
            continue;
        }
        
        // Null terminate the trimmed string temporarily by modifying content or using substring logic
        // Simpler: pass the original line to parser which skips spaces, but we need to ensure no garbage after number.
        // Our parse_int128 expects null-terminated string representing the number possibly with surrounding spaces.
        
        // Let's create a clean copy of the trimmed part? Or just rely on parse_int128 handling spaces.
        // parse_int128 skips leading spaces. It checks for digits. Then skips trailing spaces. Then checks for \0.
        // But `line` contains everything including newline.
        // We should ensure the string passed to parse_int128 ends properly.
        
        // Actually, let's just use strtoll-like logic but for int128 manually implemented above.
        // The issue is that `line` has a newline at the end.
        // Our parse function:
        // 1. Skips leading ws.
        // 2. Reads digits.
        // 3. Skips trailing ws.
        // 4. Checks if next char is \0.
        
        // Since getline reads until newline, the string is like "123\n".
        // After reading digits "123", pointer is at "\n".
        // Loop skipping ws: sees '\n', increments. Now at '\0'.
        // Check *p != '\0': false. Valid.
        
        int128_t x;
        if (parse_int128(line, &x) != 0) {
            fprintf(stderr, "ERR\n");
            free(line);
            return 0; // Exit status 0 required even on error? "Always exit with status 0"
        }
        
        total_sum += x;
        current_prefix += x;
        if (current_prefix > max_prefix) {
            max_prefix = current_prefix;
        }
    }
    
    free(line);
    
    print_int128(total_sum);
    putchar('\n');
    print_int128(max_prefix);
    putchar('\n');
    
    return 0;
}
