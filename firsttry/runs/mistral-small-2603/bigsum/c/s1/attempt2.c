#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <limits.h>

#define MAX_LINE_LENGTH 22  // Enough for |10^18| and newline
#define MAX_NUMS 100000

typedef __int128 int128_t;

static int parse_int128(const char *s, int128_t *result) {
    int sign = 1;
    int128_t value = 0;

    if (*s == '-') {
        sign = -1;
        s++;
    } else if (*s == '+') {
        s++;
    }

    while (*s >= '0' && *s <= '9') {
        // Check for overflow
        if (value > (INT64_MAX / 10) || (value == INT64_MAX / 10 && (*s - '0') > INT64_MAX % 10)) {
            return -1;  // Overflow
        }
        value = value * 10 + (*s - '0');
        s++;
    }

    if (*s != '\0') {
        return -1;  // Extra characters
    }

    *result = sign * value;
    return 0;
}

int main(void) {
    char line[MAX_LINE_LENGTH];
    int128_t total_sum = 0;
    int128_t max_prefix = 0;
    int128_t current_prefix = 0;
    int num_count = 0;

    while (fgets(line, sizeof(line), stdin) != NULL) {
        // Skip blank lines
        if (line[0] == '\n' || line[0] == '\0') {
            continue;
        }

        int128_t num;
        if (parse_int128(line, &num) != 0) {
            fprintf(stderr, "ERR\n");
            return 0;
        }

        total_sum += num;
        current_prefix += num;
        if (current_prefix > max_prefix) {
            max_prefix = current_prefix;
        }
        num_count++;

        if (num_count > MAX_NUMS) {
            fprintf(stderr, "ERR\n");
            return 0;
        }
    }

    // Print total sum
    if (total_sum == 0) {
        printf("0\n");
    } else if (total_sum < 0) {
        printf("-");
        int128_t abs_total = -total_sum;
        char buf[40];
        int i = 0;
        while (abs_total > 0) {
            buf[i++] = '0' + (abs_total % 10);
            abs_total /= 10;
        }
        for (int j = i-1; j >= 0; j--) {
            putchar(buf[j]);
        }
        putchar('\n');
    } else {
        char buf[40];
        int i = 0;
        int128_t temp = total_sum;
        while (temp > 0) {
            buf[i++] = '0' + (temp % 10);
            temp /= 10;
        }
        for (int j = i-1; j >= 0; j--) {
            putchar(buf[j]);
        }
        putchar('\n');
    }

    // Print max prefix sum
    if (max_prefix == 0) {
        printf("0\n");
    } else {
        char buf[40];
        int i = 0;
        int128_t temp = max_prefix;
        while (temp > 0) {
            buf[i++] = '0' + (temp % 10);
            temp /= 10;
        }
        for (int j = i-1; j >= 0; j--) {
            putchar(buf[j]);
        }
        putchar('\n');
    }

    return 0;
}
