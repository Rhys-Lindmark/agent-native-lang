#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <math.h>

#define MAX_LINE 100

typedef struct {
    int year;
    int month;
    int day;
} Date;

static int is_leap(int year) {
    return (year % 4 == 0 && year % 100 != 0) || (year % 400 == 0);
}

static int days_in_month(int year, int month) {
    switch (month) {
        case 1: case 3: case 5: case 7: case 8: case 10: case 12:
            return 31;
        case 4: case 6: case 9: case 11:
            return 30;
        case 2:
            return is_leap(year) ? 29 : 28;
        default:
            return 0;
    }
}

static int is_valid_date(const Date *d) {
    if (d->year < 1 || d->year > 9999)
        return 0;
    if (d->month < 1 || d->month > 12)
        return 0;
    if (d->day < 1 || d->day > days_in_month(d->year, d->month))
        return 0;
    return 1;
}

static void parse_date(const char *s, Date *d) {
    if (strlen(s) != 10 || s[4] != '-' || s[7] != '-')
        d->year = -1;
    else {
        d->year = (s[0] - '0') * 1000 + (s[1] - '0') * 100 +
                  (s[2] - '0') * 10 + (s[3] - '0');
        d->month = (s[5] - '0') * 10 + (s[6] - '0');
        d->day = (s[8] - '0') * 10 + (s[9] - '0');
    }
}

static long date_to_days(const Date *d) {
    long y = d->year - 1;
    long m = d->month - 1;
    long total = y * 365L + y / 4 - y / 100 + y / 400;
    for (int i = 0; i < m; i++)
        total += days_in_month(d->year, i + 1);
    total += d->day - 1;
    return total;
}

static void days_to_date(long days, Date *d) {
    d->year = 1;
    while (1) {
        long y_days = 365L + is_leap(d->year);
        if (days < y_days) break;
        days -= y_days;
        d->year++;
    }
    d->month = 1;
    while (1) {
        int m_days = days_in_month(d->year, d->month);
        if (days < m_days) break;
        days -= m_days;
        d->month++;
    }
    d->day = days + 1;
}

static void add_days(const Date *d, int days, Date *result) {
    long total = date_to_days(d) + days;
    if (total < 0 || total > 3652058L)
        result->year = -1; /* out of range */
    else
        days_to_date(total, result);
}

static int date_diff(const Date *d1, const Date *d2) {
    return (int)(date_to_days(d1) - date_to_days(d2));
}

static const char *weekday_name(const Date *d) {
    /* 0001-01-01 was Monday */
    static const char *names[] = {
        "Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"
    };
    long days = date_to_days(d);
    return names[days % 7];
}

static void process_line(const char *line) {
    char op1[MAX_LINE + 1], op2[MAX_LINE + 1], op3[MAX_LINE + 1];
    int n;

    if (sscanf(line, "%s %s", op1, op2) == 2) {
        if (strcmp(op1, "weekday") == 0) {
            Date d;
            parse_date(op2, &d);
            if (!is_valid_date(&d))
                goto err;
            puts(weekday_name(&d));
            return;
        }

        if (sscanf(line, "%s + %d", op1, &n) == 2) {
            Date d;
            parse_date(op1, &d);
            if (!is_valid_date(&d))
                goto err;
            Date res;
            add_days(&d, n, &res);
            if (!is_valid_date(&res))
                goto err;
            printf("%04d-%02d-%02d\n", res.year, res.month, res.day);
            return;
        }

        if (sscanf(line, "%s - %s", op1, op3) == 2) {
            Date d1, d2;
            parse_date(op1, &d1);
            parse_date(op3, &d2);
            if (!is_valid_date(&d1) || !is_valid_date(&d2))
                goto err;
            int diff = date_diff(&d1, &d2);
            printf("%d\n", diff);
            return;
        }
    }

err:
    puts("ERR");
}

int main(void) {
    char line[MAX_LINE + 2];
    while (fgets(line, sizeof(line), stdin)) {
        size_t len = strlen(line);
        if (len > 0 && line[len - 1] == '\n')
            line[len - 1] = '\0';
        if (line[0] != '\0') /* ignore blank lines */
            process_line(line);
    }
    return 0;
}
