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

static const int DAYS_IN_MONTH[] = {0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};

bool is_leap(int y) {
    return (y % 4 == 0 && (y % 100 != 0 || y % 400 == 0));
}

bool is_valid_date(int y, int m, int d) {
    if (y < 1 || y > 9999 || m < 1 || m > 12 || d < 1) return false;
    int dim = DAYS_IN_MONTH[m];
    if (m == 2 && is_leap(y)) dim = 29;
    return d <= dim;
}

long date_to_absolute(Date date) {
    int y = date.y;
    int m = date.m;
    if (m <= 2) {
        y--;
        m += 12;
    }
    // Proleptic Gregorian formula for days since 0000-03-01
    return (365L * y) + (y / 4) - (y / 100) + (y / 400) + (306L * (m + 1) / 10) - 428;
}

Date absolute_to_date(long abs_days) {
    // Offset to match the date_to_absolute logic
    long y = (abs_days + 428) / 365; // Approximation
    // Refine year using a loop or formula; since range is small (1-9999), simple search works
    // but we use a more robust mathematical approach.
    
    // Using a simplified version of the algorithm to convert back
    // We start from a known point and iterate years
    Date d = {1, 1, 1};
    long current = date_to_absolute(d);
    long diff = abs_days - current;
    
    int year = 1;
    while (1) {
        int days_in_year = is_leap(year) ? 366 : 365;
        if (diff < days_in_year) break;
        diff -= days_in_year;
        year++;
    }
    
    d.y = year;
    int month = 1;
    while (1) {
        int dim = DAYS_IN_MONTH[month];
        if (month == 2 && is_leap(year)) dim = 29;
        if (diff < dim) break;
        diff -= dim;
        month++;
    }
    d.m = month;
    d.d = (int)diff + 1;
    return d;
}

bool parse_date(const char *s, Date *d) {
    if (strlen(s) != 10 || s[4] != '-' || s[7] != '-') return false;
    if (s[0] == '-' || s[5] == '-' || s[8] == '-') return false; // Basic check for non-digits
    for(int i=0; i<10; i++) if(i!=4 && i!=7 && (s[i] < '0' || s[i] > '9')) return false;
    
    int y, m, day;
    if (sscanf(s, "%d-%d-%d", &y, &m, &day) != 3) return false;
    if (!is_valid_date(y, m, day)) return false;
    d->y = y; d->m = m; d->d = day;
    return true;
}

int main(void) {
    char line[256];
    while (fgets(line, sizeof(line), stdin)) {
        line[strcspn(line, "\r\n")] = 0;
        if (line[0] == '\0' || line[0] == ' ') {
            // Handle potential leading whitespace if needed, but task says "non-blank"
            char *trimmed = line;
            while(*trimmed && (*trimmed == ' ' || *trimmed == '\t')) trimmed++;
            if (*trimmed == '\0') continue;
            line = trimmed;
        }

        if (strncmp(line, "weekday ", 8) == 0) {
            Date d;
            char date_str[11];
            if (strlen(line + 8) == 10 && sscanf(line + 8, "%10s", date_str) == 1 && parse_date(date_str, &d)) {
                long abs = date_to_absolute(d);
                // 0001-01-01 was a Monday. 
                // The formula date_to_absolute(0001-01-01) results in a specific value.
                // Let's find the offset. 0001-01-01 is Monday.
                // (abs + offset) % 7
                long start_abs = date_to_absolute((Date){1, 1, 1});
                int wd = (int)((abs - start_abs + 1) % 7); // +1 because 0001-01-01 is Monday (1)
                if (wd < 0) wd += 7;
                printf("%s\n", WEEKDAYS[wd]);
            } else {
                printf("ERR\n");
            }
        } else {
            char part1[20], op[2], part2[20];
            if (sscanf(line, "%19s %1s %19s", part1, op, part2) == 3) {
                if (op[0] == '+') {
                    Date d1;
                    if (parse_date(part1, &d1)) {
                        long n;
                        if (sscanf(part2, "%ld", &n) == 1) {
                            long abs = date_to_absolute(d1) + n;
                            Date res = absolute_to_date(abs);
                            if (res.y >= 1 && res.y <= 9999 && is_valid_date(res.y, res.m, res.d)) {
                                printf("%04d-%02d-%02d\n", res.y, res.m, res.d);
                            } else {
                                printf("ERR\n");
                            }
                        } else { printf("ERR\n"); }
                    } else { printf("ERR\n"); }
                } else if (op[0] == '-') {
                    Date d1, d2;
                    if (parse_date(part1, &d1) && parse_date(part2, &d2)) {
                        printf("%ld\n", date_to_absolute(d1) - date_to_absolute(d2));
                    } else {
                        printf("ERR\n");
                    }
                } else {
                    printf("ERR\n");
                }
            } else {
                printf("ERR\n");
            }
        }
    }
    return 0;
}

