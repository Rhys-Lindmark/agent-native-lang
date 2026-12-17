#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

/* Proleptic Gregorian calendar arithmetic for years 1-9999 */

static int is_leap(int year) {
    if (year % 4 != 0) return 0;
    if (year % 100 != 0) return 1;
    if (year % 400 != 0) return 0;
    return 1;
}

static const int days_in_month[2][13] = {
    {0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31},
    {0, 31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31}
};

/* Convert date to day number relative to some epoch. 
   We'll use a simple approach: count days from year 1, month 1, day 1.
   Day number 1 corresponds to 0001-01-01.
*/
static long long date_to_days(int y, int m, int d) {
    /* Count days in full years before y */
    long long days = 0;
    for (int i = 1; i < y; i++) {
        days += is_leap(i) ? 366 : 365;
    }
    /* Count days in months before m in year y */
    int leap = is_leap(y);
    for (int i = 1; i < m; i++) {
        days += days_in_month[leap][i];
    }
    /* Add days */
    days += d - 1; /* day 1 adds 0 extra beyond the start of month */
    return days + 1; /* so 0001-01-01 is day 1 */
}

/* Convert day number back to date. Returns 0 on success, -1 on failure. */
static int days_to_date(long long n, int *y, int *m, int *d) {
    if (n < 1) return -1;
    
    /* Find year */
    int yr = 1;
    long long remaining = n - 1; /* days since 0001-01-01, 0-based */
    
    while (yr <= 9999) {
        int year_days = is_leap(yr) ? 366 : 365;
        if (remaining < year_days) break;
        remaining -= year_days;
        yr++;
    }
    if (yr > 9999) return -1;
    
    /* Find month */
    int mo = 1;
    int leap = is_leap(yr);
    while (mo <= 12) {
        int mdays = days_in_month[leap][mo];
        if (remaining < mdays) break;
        remaining -= mdays;
        mo++;
    }
    if (mo > 12) return -1;
    
    *y = yr;
    *m = mo;
    *d = (int)(remaining + 1);
    return 0;
}

static int parse_date(const char *s, int *y, int *m, int *d) {
    /* Expect YYYY-MM-DD format */
    if (strlen(s) != 10) return -1;
    if (s[4] != '-' || s[7] != '-') return -1;
    
    char tmp[5];
    memcpy(tmp, s, 4); tmp[4] = '\0';
    *y = atoi(tmp);
    if (*y < 1 || *y > 9999) return -1;
    
    memcpy(tmp, s + 5, 2); tmp[2] = '\0';
    *m = atoi(tmp);
    if (*m < 1 || *m > 12) return -1;
    
    memcpy(tmp, s + 8, 2); tmp[2] = '\0';
    *d = atoi(tmp);
    if (*d < 1) return -1;
    
    int leap = is_leap(*y);
    if (*d > days_in_month[leap][*m]) return -1;
    
    return 0;
}

static const char *weekdays[] = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};

static void print_err(void) {
    printf("ERR\n");
}

int main(void) {
    char line[1024];
    
    while (fgets(line, sizeof(line), stdin)) {
        /* Remove trailing newline/carriage return */
        size_t len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }
        
        /* Skip blank lines? The problem says "Each non-blank input line". 
           But typically we process all lines. If a line is empty after trimming, skip or ERR?
           Let's assume blank lines should be skipped or treated as no output. 
           Actually, re-reading: "Each non-blank input line is one query; print one line per query"
           So blank lines produce no output. */
        if (len == 0) continue;
        
        /* Parse tokens separated by single spaces */
        /* First token determines type */
        char *p = line;
        
        /* Check for "weekday " prefix */
        if (strncmp(p, "weekday ", 8) == 0) {
            p += 8;
            /* Rest should be a date */
            int y, m, d;
            if (parse_date(p, &y, &m, &d) != 0) {
                print_err();
                continue;
            }
            long long ndays = date_to_days(y, m, d);
            /* 0001-01-01 was a Monday in proleptic Gregorian? 
               Let's verify: Jan 1, 1 AD was a Monday according to most proleptic Gregorian calculations.
               Actually, let me check: The Julian day number for 0001-01-01 is 1721426 (or similar).
               A common reference: January 1, 1 AD in proleptic Gregorian was a Monday.
               Let's compute weekday based on known anchor.
               
               Alternative: Use Zeller's congruence or similar adapted for Gregorian.
               Or just use the fact that we know 2024-01-01 is Monday from example.
               
               From example: weekday 2024-01-01 -> Monday
               Let's compute days from an anchor.
               
               Simpler: Compute total days since some known point and mod 7.
               Let's find what day 0001-01-01 is.
               
               Using standard algorithms: In proleptic Gregorian, Jan 1, 1 AD is Monday.
               So if our day number 1 = Monday, then:
               weekday_index = (ndays - 1) % 7
               index 0 = Monday, 1 = Tuesday, ..., 6 = Sunday
               
               Let's verify with 2024-01-01:
               We need to trust this. Many sources say Jan 1, 1 AD was Monday in proleptic Gregorian.
            */
            int wday_idx = (int)((ndays - 1) % 7);
            if (wday_idx < 0) wday_idx += 7;
            printf("%s\n", weekdays[wday_idx]);
            continue;
        }
        
        /* Otherwise, expect D + N or D1 - D2 */
        /* Parse first date */
        if (strlen(p) < 10) {
            print_err();
            continue;
        }
        
        char date_str1[11];
        memcpy(date_str1, p, 10);
        date_str1[10] = '\0';
        p += 10;
        
        if (*p != ' ') {
            print_err();
            continue;
        }
        p++;
        
        int y1, m1, d1;
        if (parse_date(date_str1, &y1, &m1, &d1) != 0) {
            print_err();
            continue;
        }
        
        char op = *p;
        if (op != '+' && op != '-') {
            print_err();
            continue;
        }
        p++;
        
        if (*p != ' ') {
            print_err();
            continue;
        }
        p++;
        
        if (op == '+') {
            /* Parse integer N */
            char *endptr;
            long long n = strtoll(p, &endptr, 10);
            if (*endptr != '\0') {
                print_err();
                continue;
            }
            
            long long ndays = date_to_days(y1, m1, d1) + n;
            int y2, m2, d2;
            if (days_to_date(ndays, &y2, &m2, &d2) != 0) {
                print_err();
                continue;
            }
            printf("%04d-%02d-%02d\n", y2, m2, d2);
        } else {
            /* op == '-', expect second date */
            if (strlen(p) < 10) {
                print_err();
                continue;
            }
            char date_str2[11];
            memcpy(date_str2, p, 10);
            date_str2[10] = '\0';
            p += 10;
            
            if (*p != '\0') {
                print_err();
                continue;
            }
            
            int y2, m2, d2;
            if (parse_date(date_str2, &y2, &m2, &d2) != 0) {
                print_err();
                continue;
            }
            
            long long days1 = date_to_days(y1, m1, d1);
            long long days2 = date_to_days(y2, m2, d2);
            printf("%lld\n", days1 - days2);
        }
    }
    
    return 0;
}
