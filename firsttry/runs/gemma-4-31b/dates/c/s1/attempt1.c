#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

typedef struct {
    int y, m, d;
} Date;

static const char *WEEKDAYS[] = {
    "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"
};

static const int DAYS_IN_MONTH[] = { 0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31 };

bool is_leap(int y) {
    return (y % 4 == 0 && (y % 100 != 0 || y % 400 == 0));
}

bool is_valid_date(int y, int m, int d) {
    if (y < 1 || y > 9999 || m < 1 || m > 12 || d < 1) return false;
    int max_d = DAYS_IN_MONTH[m];
    if (m == 2 && is_leap(y)) max_d = 29;
    return d <= max_d;
}

long date_to_abs(Date date) {
    int y = date.y;
    int m = date.m;
    if (m <= 2) {
        y--;
        m += 12;
    }
    // Proleptic Gregorian formula for days since 0000-03-01
    return (365L * y) + (y / 4) - (y / 100) + (y / 400) + (306L * (m + 1) / 10) + date.d - 428;
}

Date abs_to_date(long abs) {
    // Shift to range where formula works (start from 0000-03-01)
    // We use a known epoch: 0001-01-01 is abs 0 in our mapping
    // But let's use a simpler approach for the inverse:
    // The formula used in date_to_abs is based on the "civil" day count.
    // Let's use a more robust iterative or mathematical conversion.
    
    // 0001-01-01 is day 0.
    // A 400-year cycle is 146097 days.
    long total_days = abs;
    if (total_days < 0) return (Date){0, 0, 0}; // Out of range

    // Adjust to 0000-03-01 epoch for the formula
    // 0001-01-01 is 428 days after 0000-03-01 is not quite right.
    // Let's use a simpler approach:
    // 0001-01-01 is the baseline.
    long days = abs + 719468; // Offset to Unix Epoch (1970-01-01)
    
    // This is a standard conversion from days since epoch to date
    // Using the algorithm from "Calendrical Calculations"
    long z = days + 68569;
    long era = (z >= 0 ? z : z - 1) / 3652425;
    unsigned long long zn = (unsigned long long)(z - era * 3652425);
    long zeta = (unsigned long long)(zn - 365242) / 146097;
    unsigned long long epsilon = (unsigned long long)(zn - zeta * 146097);
    long day_of_cycle = (epsilon >= 0 ? epsilon : epsilon - 1);
    
    // This is getting complex. Let's use a simpler approach:
    // Find year by estimation then refine.
    long y = (abs / 365) + 1;
    long days_passed = 0;
    // This is slow but safe for Y=9999
    // We can optimize by jumping 400 year blocks.
    long cycles = abs / 146097;
    y = 1 + cycles * 400;
    days_passed = cycles * 146097;
    
    while (days_passed + (is_leap(y) ? 366 : 365) <= abs) {
        days_passed += (is_leap(y) ? 366 : 365);
        y++;
    }
    
    int day_of_year = abs - days_passed + 1;
    int m = 1;
    while (1) {
        int dim = DAYS_IN_MONTH[m];
        if (m == 2 && is_leap(y)) dim = 29;
        if (day_of_year <= dim) break;
        day_of_year -= dim;
        m++;
    }
    return (Date){(int)y, m, day_of_year};
}

bool parse_date(const char *s, Date *d) {
    if (strlen(s) != 10) return false;
    if (s[4] != '-' || s[7] != '-') return false;
    for (int i = 0; i < 10; i++) {
        if (i == 4 || i == 7) continue;
        if (s[i] < '0' || s[i] > '9') return false;
    }
    d->y = atoi(s);
    d->m = atoi(s + 5);
    d->d = atoi(s + 8);
    return is_valid_date(d->y, d->m, d->d);
}

int main() {
    char line[256];
    while (fgets(line, sizeof(line), stdin)) {
        line[strcspn(line, "\n")] = 0;
        char *trimmed = line;
        while (*trimmed == ' ') trimmed++;
        if (*trimmed == '\0') continue;

        char part1[32], part2[32], part3[32];
        int n_parts = sscanf(trimmed, "%s %s %s", part1, part2, part3);

        if (n_parts == 3 && strcmp(part2, "+") == 0) {
            Date d1;
            if (!parse_date(part1, &d1)) { printf("ERR\n"); continue; }
            char *endptr;
            long offset = strtol(part3, &endptr, 10);
            if (*endptr != '\0') { printf("ERR\n"); continue; }
            
            long abs = date_to_abs(d1) + offset;
            if (abs < 0) { printf("ERR\n"); continue; }
            Date res = abs_to_date(abs);
            if (res.y < 1 || res.y > 9999) printf("ERR\n");
            else printf("%04d-%02d-%02d\n", res.y, res.m, res.d);
        } else if (n_parts == 3 && strcmp(part2, "-") == 0) {
            Date d1, d2;
            if (!parse_date(part1, &d1) || !parse_date(part3, &d2)) { printf("ERR\n"); continue; }
            printf("%ld\n", date_to_abs(d1) - date_to_abs(d2));
        } else if (n_parts == 2 && strcmp(part1, "weekday") == 0) {
            Date d;
            if (!parse_date(part2, &d)) { printf("ERR\n"); continue; }
            // 0001-01-01 was a Monday
            long abs = date_to_abs(d);
            printf("%s\n", WEEKDAYS[(abs + 1) % 7]);
        } else {
            printf("ERR\n");
        }
    }
    return 0;
}

