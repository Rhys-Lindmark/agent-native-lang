#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>

/* Days from 0001-01-01 (day 0) to given date. Proleptic Gregorian. */
static long long to_days(int y, int m, int d) {
    /* Use a formula counting days before year, month, day. */
    long long yy = y - 1;
    long long days = yy * 365 + yy / 4 - yy / 100 + yy / 400;
    static const int mdays[] = {0,31,28,31,30,31,30,31,31,30,31,30,31};
    for (int i = 1; i < m; i++) days += mdays[i];
    if (m > 2 && ((y % 4 == 0 && y % 100 != 0) || (y % 400 == 0))) days += 1;
    days += d - 1;
    return days;
}

static int is_leap(int y) {
    return (y % 4 == 0 && y % 100 != 0) || (y % 400 == 0);
}

static int days_in_month(int y, int m) {
    static const int mdays[] = {0,31,28,31,30,31,30,31,31,30,31,30,31};
    if (m == 2 && is_leap(y)) return 29;
    return mdays[m];
}

/* Convert days since 0001-01-01 back to date. */
static void from_days(long long days, int *y, int *m, int *d) {
    /* Estimate year */
    long long y_est = days / 366 + 1;
    /* Adjust */
    while (to_days((int)y_est, 1, 1) > days) y_est--;
    while (to_days((int)y_est + 1, 1, 1) <= days) y_est++;
    int yy = (int)y_est;
    long long rem = days - to_days(yy, 1, 1);
    int mm = 1;
    while (rem >= days_in_month(yy, mm)) {
        rem -= days_in_month(yy, mm);
        mm++;
    }
    *y = yy;
    *m = mm;
    *d = (int)rem + 1;
}

static int valid_date(int y, int m, int d) {
    if (y < 1 || y > 9999) return 0;
    if (m < 1 || m > 12) return 0;
    if (d < 1 || d > days_in_month(y, m)) return 0;
    return 1;
}

static int parse_date(const char *s, int *y, int *m, int *d) {
    if (strlen(s) != 10) return 0;
    if (s[4] != '-' || s[7] != '-') return 0;
    for (int i = 0; i < 10; i++) {
        if (i == 4 || i == 7) continue;
        if (s[i] < '0' || s[i] > '9') return 0;
    }
    *y = (s[0]-'0')*1000 + (s[1]-'0')*100 + (s[2]-'0')*10 + (s[3]-'0');
    *m = (s[5]-'0')*10 + (s[6]-'0');
    *d = (s[8]-'0')*10 + (s[9]-'0');
    return valid_date(*y, *m, *d);
}

static int parse_int(const char *s, long long *out) {
    if (*s == '\0') return 0;
    const char *p = s;
    int neg = 0;
    if (*p == '-') { neg = 1; p++; }
    else if (*p == '+') { p++; }
    if (*p == '\0') return 0;
    long long v = 0;
    while (*p) {
        if (*p < '0' || *p > '9') return 0;
        v = v * 10 + (*p - '0');
        if (v > 1000000000000LL) return 0;
        p++;
    }
    *out = neg ? -v : v;
    return 1;
}

/* Split line into tokens by single spaces. Return count, or -1 if malformed spacing. */
static int tokenize(char *line, char *tokens[], int max) {
    int n = 0;
    char *p = line;
    /* trim trailing newline already done */
    while (*p) {
        if (*p == ' ') {
            /* multiple spaces or leading space => malformed */
            return -1;
        }
        if (n >= max) return -1;
        tokens[n++] = p;
        while (*p && *p != ' ') p++;
        if (*p == ' ') {
            *p = '\0';
            p++;
            if (*p == '\0') return -1; /* trailing space */
        }
    }
    return n;
}

static const char *weekday_name(long long days) {
    /* 0001-01-01 is Monday. days % 7: 0=Monday */
    static const char *names[] = {"Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"};
    long long r = days % 7;
    if (r < 0) r += 7;
    return names[r];
}

int main(void) {
    char line[512];
    while (fgets(line, sizeof(line), stdin)) {
        size_t len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }
        if (len == 0) continue; /* blank line, skip */

        char *tokens[8];
        int n = tokenize(line, tokens, 8);
        if (n <= 0) { printf("ERR\n"); continue; }

        int ok = 0;
        if (n == 3 && strcmp(tokens[1], "+") == 0) {
            int y, m, d;
            long long add;
            if (parse_date(tokens[0], &y, &m, &d) && parse_int(tokens[2], &add)) {
                long long base = to_days(y, m, d);
                long long res = base + add;
                /* valid range: 0001-01-01 (0) to 9999-12-31 */
                long long maxday = to_days(9999, 12, 31);
                if (res >= 0 && res <= maxday) {
                    int ry, rm, rd;
                    from_days(res, &ry, &rm, &rd);
                    printf("%04d-%02d-%02d\n", ry, rm, rd);
                    ok = 1;
                }
            }
        } else if (n == 3 && strcmp(tokens[1], "-") == 0) {
            int y1, m1, d1, y2, m2, d2;
            if (parse_date(tokens[0], &y1, &m1, &d1) && parse_date(tokens[2], &y2, &m2, &d2)) {
                long long diff = to_days(y1, m1, d1) - to_days(y2, m2, d2);
                printf("%lld\n", diff);
                ok = 1;
            }
        } else if (n == 2 && strcmp(tokens[0], "weekday") == 0) {
            int y, m, d;
            if (parse_date(tokens[1], &y, &m, &d)) {
                long long days = to_days(y, m, d);
                printf("%s\n", weekday_name(days));
                ok = 1;
            }
        }

        if (!ok) printf("ERR\n");
    }
    return 0;
}
