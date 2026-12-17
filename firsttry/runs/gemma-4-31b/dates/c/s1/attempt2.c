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

/* Returns the number of days since 0001-01-01 (where 0001-01-01 = 0) */
long date_to_abs(Date date) {
    long y = date.y;
    int m = date.m;
    if (m <= 2) {
        y--;
        m += 12;
    }
    // Standard formula for Gregorian days since 0000-03-01
    // Adjusted to make 0001-01-01 = 0
    long days = (365L * y) + (y / 4) - (y / 100) + (y / 400) + (306L * (m + 1) / 10) + date.d - 428;
    // The formula above yields 0 for 0000-03-01.
    // 0001-01-01 is day 366 in that system (365 days in yr 0 + 1 day).
    // We subtract the value of 0001-01-01 to normalize.
    return days - 366; 
}

/* Corrected version using a more stable approach */
long date_to_abs_fixed(Date date) {
    long y = date.y - 1;
    long days = y * 365 + y / 4 - y / 100 + y / 400;
    for (int i = 1; i < date.m; i++) {
        days += DAYS_IN_MONTH[i];
        if (i == 2 && is_leap(date.y)) days++;
    }
    days += date.d - 1;
    return days;
}

Date abs_to_date(long abs) {
    long y = 1;
    // Jump by 400-year cycles (146097 days)
    long cycles = abs / 146097;
    y += cycles * 400;
    long days_passed = cycles * 146097;
    
    while (days_passed + (is_leap(y) ? 366 : 365) <= abs) {
        days_passed += (is_leap(y) ? 366 : 365);
        y++;
    }
    
    int day_of_year = (int)(abs - days_passed) + 1;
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
        line[strcspn(line, "\r\n")] = 0;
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
            
            long abs = date_to_abs_fixed(d1) + offset;
            if (abs < 0) { printf("ERR\n"); continue; }
            Date res = abs_to_date(abs);
            if (res.y < 1 || res.y > 9999) printf("ERR\n");
            else printf("%04d-%02d-%02d\n", res.y, res.m, res.d);
        } else if (n_parts == 3 && strcmp(part2, "-") == 0) {
            Date d1, d2;
            if (!parse_date(part1, &d1) || !parse_date(part3, &d2)) { printf("ERR\n"); continue; }
            printf("%ld\n", date_to_abs_fixed(d1) - date_to_abs_fixed(d2));
        } else if (n_parts == 2 && strcmp(part1, "weekday") == 0) {
            Date d;
            if (!parse_date(part2, &d)) { printf("ERR\n"); continue; }
            // 0001-01-01 was a Monday.
            // (0 + 1) % 7 = 1 -> Monday
            long abs = date_to_abs_fixed(d);
            printf("%s\n", WEEKDAYS[(abs + 1) % 7]);
        } else {
            printf("ERR\n");
        }
    }
    return 0;
}
