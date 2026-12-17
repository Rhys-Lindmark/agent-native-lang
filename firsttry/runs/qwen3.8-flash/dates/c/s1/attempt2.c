#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <errno.h>

/* Proleptic Gregorian calendar arithmetic */

static int is_leap(int year) {
    if (year % 400 == 0) return 1;
    if (year % 100 == 0) return 0;
    if (year % 4 == 0) return 1;
    return 0;
}

static const int days_in_month[2][12] = {
    {31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31},
    {31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31}
};

static int valid_date(int y, int m, int d) {
    if (y < 1 || y > 9999) return 0;
    if (m < 1 || m > 12) return 0;
    if (d < 1 || d > days_in_month[is_leap(y)][m-1]) return 0;
    return 1;
}

/* Convert date to day number since epoch. Epoch chosen as 0001-01-01 = day 0 */
static long date_to_days(int y, int m, int d) {
    /* Days from year 1 to start of year y */
    long days = 0;
    /* Number of leap years before year y: years 1..y-1 */
    /* Leap years are divisible by 4, except centuries not divisible by 400 */
    /* Count in [1, y-1]: floor((y-1)/4) - floor((y-1)/100) + floor((y-1)/400) */
    int yy = y - 1;
    long leaps = yy / 4 - yy / 100 + yy / 400;
    days = (long)(yy * 365 + leaps);
    
    /* Add days for months in year y */
    for (int i = 0; i < m - 1; i++) {
        days += days_in_month[is_leap(y)][i];
    }
    
    /* Add day within month (d-1 because Jan 1 is day 0 offset within the year part already counted via loop? No.) */
    /* Actually, let's think carefully:
       For Jan 1, m=1, d=1: months loop runs 0 times, so we add d-1 = 0. Good.
       For Jan 2, m=1, d=2: months loop runs 0 times, add d-1=1. Good.
       For Feb 1, m=2, d=1: months loop adds Jan days (31), then add d-1=0. So total 31. Good.
    */
    days += d - 1;
    return days;
}

/* Convert day number back to date. Returns 0 on failure (out of range). */
static int days_to_date(long n, int *yp, int *mp, int *dp) {
    /* n is days since 0001-01-01 */
    if (n < 0) return 0;
    
    /* Binary search or iterative find year */
    /* Estimate year first */
    int y = 1;
    /* Each 400-year cycle has 146097 days */
    long cycles = n / 146097;
    y = (int)(cycles * 400 + 1);
    long remaining = n - cycles * 146097L;
    
    /* Now find year within this cycle */
    /* remaining is days into the cycle starting at year y (which is 1 mod 400 effectively) */
    /* We need to find how many full years fit in remaining */
    while (remaining >= 365) {
        int leap = is_leap(y);
        int year_days = leap ? 366 : 365;
        if (remaining < year_days) break;
        remaining -= year_days;
        y++;
    }
    
    if (y > 9999) return 0;
    
    int m = 1;
    const int *dim = days_in_month[is_leap(y)];
    while (m <= 12 && remaining >= dim[m-1]) {
        remaining -= dim[m-1];
        m++;
    }
    
    if (m > 12) return 0;
    
    int d = (int)remaining + 1;
    
    if (!valid_date(y, m, d)) return 0;
    
    *yp = y;
    *mp = m;
    *dp = d;
    return 1;
}

static void print_err(void) {
    printf("ERR\n");
}

static int parse_date(const char *s, int *y, int *m, int *d) {
    if (strlen(s) != 10) return 0;
    if (s[4] != '-' || s[7] != '-') return 0;
    for (int i = 0; i < 10; i++) {
        if (i == 4 || i == 7) continue;
        if (!isdigit((unsigned char)s[i])) return 0;
    }
    char buf[5];
    strncpy(buf, s, 4); buf[4] = '\0';
    *y = atoi(buf);
    strncpy(buf, s+5, 2); buf[2] = '\0';
    *m = atoi(buf);
    strncpy(buf, s+8, 2); buf[2] = '\0';
    *d = atoi(buf);
    return 1;
}

int main(void) {
    char line[256];
    while (fgets(line, sizeof(line), stdin)) {
        /* Remove trailing newline/carriage return */
        size_t len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }
        
        /* Skip blank lines */
        int all_blank = 1;
        for (size_t i = 0; i < len; i++) {
            if (!isspace((unsigned char)line[i])) { all_blank = 0; break; }
        }
        if (all_blank) continue;
        
        /* Parse tokens separated by single spaces */
        /* The format is strict: tokens separated by single spaces */
        /* Let's split manually */
        
        /* Check for "weekday" prefix */
        if (strncmp(line, "weekday ", 8) == 0) {
            const char *rest = line + 8;
            /* rest should be exactly a date YYYY-MM-DD with no extra chars */
            if (strlen(rest) != 10) { print_err(); continue; }
            int y, m, d;
            if (!parse_date(rest, &y, &m, &d)) { print_err(); continue; }
            if (!valid_date(y, m, d)) { print_err(); continue; }
            
            long days = date_to_days(y, m, d);
            /* 0001-01-01 was a Monday? Let's verify.
               Known: 2024-01-01 is Monday.
               Let's compute weekday from a known reference.
               Or use Zeller-like formula.
               
               Simpler: 0001-01-01 is a Monday in proleptic Gregorian? 
               Actually, let's check: 2024-01-01 is Monday.
               Days between 0001-01-01 and 2024-01-01:
               date_to_days(2024,1,1) = ?
               Let me just compute weekday using modulo 7.
               
               Reference: 0001-01-01. What day was it?
               According to various sources, January 1, 1 AD was a Saturday in Julian, but proleptic Gregorian...
               Let's use a reliable anchor. 2000-01-01 was a Saturday.
               
               Better approach: Compute days since a known reference day whose weekday we know.
               Let's use 0001-01-01. I'll look up: In proleptic Gregorian calendar, 0001-01-01 is a Monday.
               Wait, let me double-check with 2024-01-01 = Monday.
               
               Let me compute date_to_days(2024,1,1):
               y=2024, m=1, d=1
               yy=2023
               leaps = 2023/4 - 2023/100 + 2023/400 = 505 - 20 + 5 = 490
               days = 2023*365 + 490 = 738395 + 490 = 738885
               months loop: 0
               d-1 = 0
               total = 738885
               
               738885 % 7 = ?
               738885 / 7 = 105555 exactly? 7*105555 = 738885. Yes!
               So 738885 % 7 = 0.
               
               If 0001-01-01 is day 0, and 2024-01-01 is day 738885 which is ≡ 0 mod 7,
               and 2024-01-01 is Monday, then day 0 (0001-01-01) is also Monday.
               
               So weekday index: days % 7 where 0=Monday, 1=Tuesday, ..., 6=Sunday.
            */
            int wd = (int)(days % 7);
            static const char *names[] = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};
            printf("%s\n", names[wd]);
            continue;
        }
        
        /* Try to parse D + N or D1 - D2 */
        /* Find the operator: either " + " or " - " surrounded by single spaces */
        /* Since dates are fixed width 10, and operators are single chars with spaces around them */
        /* Format: DATE OP VALUE */
        /* DATE is 10 chars, then space, then op (+ or -), then space, then value */
        
        if (len < 13) { print_err(); continue; } /* minimum: 10 + 1 + 1 + 1 = 13 */
        
        /* Check structure: positions 0-9 date, pos 10 space, pos 11 op, pos 12 space */
        if (line[10] != ' ') { print_err(); continue; }
        char op = line[11];
        if (op != '+' && op != '-') { print_err(); continue; }
        if (line[12] != ' ') { print_err(); continue; }
        
        /* First token: date */
        char date_str[11];
        memcpy(date_str, line, 10);
        date_str[10] = '\0';
        
        int y1, m1, d1;
        if (!parse_date(date_str, &y1, &m1, &d1)) { print_err(); continue; }
        if (!valid_date(y1, m1, d1)) { print_err(); continue; }
        
        const char *second_part = line + 13;
        
        if (op == '+') {
            /* second_part is an integer N */
            /* Validate that it's a proper integer */
            char *endptr;
            errno = 0;
            long n = strtol(second_part, &endptr, 10);
            if (*endptr != '\0' || endptr == second_part) { print_err(); continue; }
            
            long days = date_to_days(y1, m1, d1);
            long result_days = days + n;
            
            int yr, mo, da;
            if (!days_to_date(result_days, &yr, &mo, &da)) { print_err(); continue; }
            printf("%04d-%02d-%02d\n", yr, mo, da);
        } else {
            /* op == '-', second_part should be a date */
            if (strlen(second_part) != 10) { print_err(); continue; }
            int y2, m2, d2;
            if (!parse_date(second_part, &y2, &m2, &d2)) { print_err(); continue; }
            if (!valid_date(y2, m2, d2)) { print_err(); continue; }
            
            long days1 = date_to_days(y1, m1, d1);
            long days2 = date_to_days(y2, m2, d2);
            printf("%ld\n", days1 - days2);
        }
    }
    return 0;
}
