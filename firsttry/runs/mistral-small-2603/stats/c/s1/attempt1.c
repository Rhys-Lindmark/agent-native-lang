#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <ctype.h>

typedef struct {
    long long num;
    long long denom;
} Fraction;

Fraction gcd_reduce(Fraction f) {
    if (f.denom == 0) {
        f.num = 0;
        f.denom = 1;
        return f;
    }

    long long a = llabs(f.num);
    long long b = llabs(f.denom);
    long long g = 1;

    while (b != 0) {
        long long t = b;
        b = a % b;
        a = t;
    }
    g = a;

    f.num /= g;
    f.denom /= g;

    if (f.denom < 0) {
        f.num = -f.num;
        f.denom = -f.denom;
    }

    return f;
}

Fraction make_fraction(long long num, long long denom) {
    Fraction f = {num, denom};
    return gcd_reduce(f);
}

Fraction add_fractions(Fraction a, Fraction b) {
    long long num = a.num * b.denom + b.num * a.denom;
    long long denom = a.denom * b.denom;
    return make_fraction(num, denom);
}

int parse_line(const char *line, int line_num, long long *value) {
    if (line[0] == '\0') {
        return 1; // valid empty line
    }

    int i = 0;
    int negative = 0;

    if (line[i] == '-') {
        negative = 1;
        i++;
    }

    if (line[i] == '\0') {
        return 0; // invalid: just a minus sign
    }

    long long num = 0;
    while (line[i] != '\0') {
        if (!isdigit(line[i])) {
            return 0; // invalid character
        }
        int digit = line[i] - '0';
        num = num * 10 + digit;
        i++;
    }

    if (negative) {
        num = -num;
    }

    if (num < -1000000000LL || num > 1000000000LL) {
        return 0;
    }

    *value = num;
    return 1;
}

int compare_ll(const void *a, const void *b) {
    long long x = *(const long long *)a;
    long long y = *(const long long *)b;
    return (x > y) - (x < y);
}

int main(void) {
    long long *numbers = malloc(100000 * sizeof(long long));
    if (!numbers) {
        fprintf(stderr, "Memory allocation failed\n");
        return 1;
    }

    int capacity = 100000;
    int count = 0;
    char *line = NULL;
    size_t len = 0;
    ssize_t read;
    int line_num = 0;
    int invalid_line = 0;

    while ((read = getline(&line, &len, stdin)) != -1) {
        line_num++;

        // Remove newline if present
        if (read > 0 && line[read - 1] == '\n') {
            line[read - 1] = '\0';
        }

        long long value;
        if (!parse_line(line, line_num, &value)) {
            invalid_line = line_num;
            break;
        }

        if (line[0] != '\0') { // Only add non-empty lines
            if (count >= capacity) {
                fprintf(stderr, "Too many numbers\n");
                free(numbers);
                free(line);
                return 1;
            }
            numbers[count++] = value;
        }
    }

    free(line);

    if (invalid_line) {
        printf("ERR %d\n", invalid_line);
        free(numbers);
        return 0;
    }

    if (count == 0) {
        printf("EMPTY\n");
        free(numbers);
        return 0;
    }

    qsort(numbers, count, sizeof(long long), compare_ll);

    // Calculate sum
    long long sum = 0;
    for (int i = 0; i < count; i++) {
        sum += numbers[i];
    }

    // Calculate min and max
    long long min = numbers[0];
    long long max = numbers[count - 1];

    // Calculate median
    int median_index = (count - 1) / 2;
    long long median = numbers[median_index];

    // Calculate mean as a fraction
    Fraction mean = make_fraction(sum, count);

    // Output results
    printf("sum %lld\n", sum);
    printf("min %lld max %lld\n", min, max);
    printf("median %lld\n", median);
    printf("mean %lld/%lld\n", mean.num, mean.denom);

    free(numbers);
    return 0;
}
