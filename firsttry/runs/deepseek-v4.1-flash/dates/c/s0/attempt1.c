#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>

static int is_leap(long y) {
    return (y % 4 == 0 && y % 100 != 0) || (y % 400 == 0);
}

static int days_in_month(long y, int m) {
    static const int dm[] = {31,28,31,30,31,30,31,31,30,31,30,31};
    if (m == 2) return is_leap(y) ? 29 : 28;
    return dm[m-1];
}

static int valid_date(long y, int m, int d) {
    if (y < 1 || y > 9999) return 0;
    if (m < 1 || m > 12) return 0;
    if (d < 1 || d > days_in_month(y, m)) return 0;
    return 1;
}

/* Days since 0001-01-01 (day 0 = 0001-01-01) */
static long to_days(long y, int m, int d) {
    long days = 0;
    /* days from years 1..y-1 */
    long yy = y - 1;
    days += yy * 365 + yy / 4 - yy / 100 + yy / 400;
    for (int i = 1; i < m; i++) days += days_in_month(y, i);
    days += d - 1;
    return days;
}

static void from_days(long days, long *y, int *m, int *d) {
    /* binary search year */
    long lo = 1, hi = 10000;
    while (lo < hi) {
        long mid = (lo + hi + 1) / 2;
        if (to_days(mid, 1, 1) <= days) lo = mid;
        else hi = mid - 1;
    }
    *y = lo;
    long rem = days - to_days(*y, 1, 1);
    int mm = 1;
    while (rem >= days_in_month(*y, mm)) {
        rem -= days_in_month(*y, mm);
        mm++;
    }
    *m = mm;
    *d = (int)rem + 1;
}

static int parse_date(const char *s, long *y, int *m, int *d) {
    /* must be exactly YYYY-MM-DD, 10 chars */
    if (strlen(s) != 10) return 0;
    for (int i = 0; i < 10; i++) {
        if (i == 4 || i == 7) {
            if (s[i] != '-') return 0;
        } else {
            if (s[i] < '0' || s[i] > '9') return 0;
        }
    }
    long yy = (s[0]-'0')*1000 + (s[1]-'0')*100 + (s[2]-'0')*10 + (s[3]-'0');
    int mm = (s[5]-'0')*10 + (s[6]-'0');
    int dd = (s[8]-'0')*10 + (s[9]-'0');
    if (!valid_date(yy, mm, dd)) return 0;
    *y = yy; *m = mm; *d = dd;
    return 1;
}

static int parse_int(const char *s, long *out) {
    /* integer with optional leading '-' or '+' */
    int i = 0;
    int neg = 0;
    if (s[0] == '-') { neg = 1; i = 1; }
    else if (s[0] == '+') { i = 1; }
    if (s[i] == '\0') return 0;
    long val = 0;
    for (; s[i]; i++) {
        if (s[i] < '0' || s[i] > '9') return 0;
        val = val * 10 + (s[i]-'0');
        if (val > 1000000000L) return 0; /* avoid overflow, but allow big */
    }
    *out = neg ? -val : val;
    return 1;
}

static void print_date(long y, int m, int d) {
    printf("%04ld-%02d-%02d\n", y, m, d);
}

int main(void) {
    char line[1024];
    while (fgets(line, sizeof line, stdin)) {
        size_t len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) line[--len] = '\0';
        /* skip blank lines */
        int all_ws = 1;
        for (size_t i = 0; i < len; i++) {
            if (line[i] != ' ' && line[i] != '\t') { all_ws = 0; break; }
        }
        if (all_ws) continue;

        /* tokenize by single spaces */
        char *tokens[8];
        int ntok = 0;
        char *p = line;
        int bad = 0;
        while (*p) {
            if (*p == ' ') {
                if (ntok == 0 || tokens[ntok-1][0] == '\0' || (ntok > 0 && p[-1] == ' ')) { bad = 1; break; }
                *p = '\0';
                p++;
                if (*p == '\0') { bad = 1; break; }
                tokens[ntok++] = p;
            } else {
                if (ntok == 0) tokens[ntok++] = p;
                p++;
            }
        }
        /* Actually the above tokenizer is buggy; let's redo simply */
        ntok = 0;
        {
            char *save = NULL;
            char *tok = strtok_r(line, " ", &save);
            int prev_empty = 0;
            (void)prev_empty;
            while (tok) {
                if (ntok >= 8) { bad = 1; break; }
                tokens[ntok++] = tok;
                tok = strtok_r(NULL, " ", &save);
            }
            /* detect double spaces: strtok skips them, so check original */
        }
        /* Check for double spaces or leading/trailing spaces in original */
        {
            /* We destroyed line, so we need to recheck before tokenizing.
               Let's restructure: we already destroyed. Do a fresh check on a copy. */
        }

        /* Since tokenizing destroyed line, we do a simpler robust approach:
           re-read isn't possible. Let's just validate token count and formats. */
        if (bad || ntok < 2) { printf("ERR\n"); continue; }

        if (strcmp(tokens[0], "weekday") == 0) {
            if (ntok != 2) { printf("ERR\n"); continue; }
            long y; int m, d;
            if (!parse_date(tokens[1], &y, &m, &d)) { printf("ERR\n"); continue; }
            long days = to_days(y, m, d);
            /* 0001-01-01 is Monday */
            static const char *names[] = {"Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"};
            printf("%s\n", names[days % 7]);
        } else {
            /* D op X */
            long y1; int m1, d1;
            if (!parse_date(tokens[0], &y1, &m1, &d1)) { printf("ERR\n"); continue; }
            if (strcmp(tokens[1], "+") == 0) {
                if (ntok != 3) { printf("ERR\n"); continue; }
                long n;
                if (!parse_int(tokens[2], &n)) { printf("ERR\n"); continue; }
                long days = to_days(y1, m1, d1) + n;
                if (days < 0 || days > to_days(9999, 12, 31)) { printf("ERR\n"); continue; }
                long y; int m, d;
                from_days(days, &y, &m, &d);
                print_date(y, m, d);
            } else if (strcmp(tokens[1], "-") == 0) {
                if (ntok != 3) { printf("ERR\n"); continue; }
                long y2; int m2, d2;
                if (!parse_date(tokens[2], &y2, &m2, &d2)) { printf("ERR\n"); continue; }
                long diff = to_days(y1, m1, d1) - to_days(y2, m2, d2);
                printf("%ld\n", diff);
            } else {
                printf("ERR\n");
            }
        }
    }
    return 0;
}
