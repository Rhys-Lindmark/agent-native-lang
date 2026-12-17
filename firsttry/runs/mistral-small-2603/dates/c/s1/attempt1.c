#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <math.h>

typedef struct {
    int year;
    int month;
    int day;
} Date;

static const char *weekdays[] = {"Monday", "Tuesday", "Wednesday",
                                "Thursday", "Friday", "Saturday", "Sunday"};

static bool is_leap_year(int year) {
    if (year % 4 != 0) return false;
    if (year % 100 != 0) return true;
    return (year % 400 == 0);
}

static int days_in_month(int year, int month) {
    static const int days[] = {31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
    if (month == 2 && is_leap_year(year)) return 29;
    return days[month - 1];
}

static bool is_valid_date(Date d) {
    if (d.year < 1 || d.year > 9999) return false;
    if (d.month < 1 || d.month > 12) return false;
    if (d.day < 1 || d.day > days_in_month(d.year, d.month)) return false;
    return true;
}

static int date_to_days(Date d) {
    int days = 0;
    for (int y = 1; y < d.year; y++) {
        days += is_leap_year(y) ? 366 : 365;
    }
    for (int m = 1; m < d.month; m++) {
        days += days_in_month(d.year, m);
    }
    days += d.day - 1;
    return days;
}

static Date days_to_date(int days) {
    Date d = {1, 1, 1};
    while (days >= (is_leap_year(d.year) ? 366 : 365)) {
        days -= is_leap_year(d.year) ? 366 : 365;
        d.year++;
    }
    while (days >= days_in_month(d.year, d.month)) {
        days -= days_in_month(d.year, d.month);
        d.month++;
    }
    d.day += days;
    return d;
}

static void print_date(Date d) {
    printf("%04d-%02d-%02d\n", d.year, d.month, d.day);
}

static bool parse_date(const char *s, Date *d) {
    if (strlen(s) != 10 || s[4] != '-' || s[7] != '-') return false;
    char year_str[5], month_str[3], day_str[3];
    memcpy(year_str, s, 4);
    year_str[4] = '\0';
    memcpy(month_str, s + 5, 2);
    month_str[2] = '\0';
    memcpy(day_str, s + 8, 2);
    day_str[2] = '\0';

    char *end;
    d->year = strtol(year_str, &end, 10);
    if (*end != '\0') return false;
    d->month = strtol(month_str, &end, 10);
    if (*end != '\0') return false;
    d->day = strtol(day_str, &end, 10);
    if (*end != '\0') return false;

    return is_valid_date(*d);
}

static void process_addition(const char *date_str, const char *num_str) {
    Date d;
    if (!parse_date(date_str, &d)) {
        printf("ERR\n");
        return;
    }

    char *end;
    long n = strtol(num_str, &end, 10);
    if (*end != '\0') {
        printf("ERR\n");
        return;
    }

    if (n > 0 && d.year > 9999 - (n / 365 + 1)) {
        printf("ERR\n");
        return;
    }
    if (n < 0 && d.year < 1 - (abs(n) / 365 + 1)) {
        printf("ERR\n");
        return;
    }

    int days = date_to_days(d) + n;
    if (days < 0 || days >= date_to_days((Date){9999, 12, 31}) + 1) {
        printf("ERR\n");
        return;
    }

    Date result = days_to_date(days);
    print_date(result);
}

static void process_subtraction(const char *date1_str, const char *date2_str) {
    Date d1, d2;
    if (!parse_date(date1_str, &d1) || !parse_date(date2_str, &d2)) {
        printf("ERR\n");
        return;
    }

    int days1 = date_to_days(d1);
    int days2 = date_to_days(d2);
    int diff = days1 - days2;

    if (diff < 0 || diff > date_to_days((Date){9999, 12, 31}) - date_to_days((Date){1, 1, 1})) {
        printf("ERR\n");
        return;
    }

    printf("%d\n", diff);
}

static void process_weekday(const char *date_str) {
    Date d;
    if (!parse_date(date_str, &d)) {
        printf("ERR\n");
        return;
    }

    int days = date_to_days(d);
    int weekday = days % 7;
    printf("%s\n", weekdays[weekday]);
}

static void process_line(const char *line) {
    char *copy = strdup(line);
    char *token = strtok(copy, " ");
    if (!token) {
        printf("ERR\n");
        free(copy);
        return;
    }

    if (strcmp(token, "weekday") == 0) {
        token = strtok(NULL, " ");
        if (!token) {
            printf("ERR\n");
            free(copy);
            return;
        }
        process_weekday(token);
    } else {
        char *date_str = token;
        token = strtok(NULL, " ");
        if (!token) {
            printf("ERR\n");
            free(copy);
            return;
        }
        if (strcmp(token, "+") == 0) {
            token = strtok(NULL, " ");
            if (!token) {
                printf("ERR\n");
                free(copy);
                return;
            }
            process_addition(date_str, token);
        } else if (strcmp(token, "-") == 0) {
            token = strtok(NULL, " ");
            if (!token) {
                printf("ERR\n");
                free(copy);
                return;
            }
            process_subtraction(date_str, token);
        } else {
            printf("ERR\n");
        }
    }
    free(copy);
}

int main(void) {
    char *line = NULL;
    size_t len = 0;
    while (getline(&line, &len, stdin) != -1) {
        if (line[0] == '\n') continue;
        // Remove trailing newline if present
        size_t line_len = strlen(line);
        if (line_len > 0 && line[line_len - 1] == '\n') {
            line[line_len - 1] = '\0';
        }
        process_line(line);
    }
    free(line);
    return 0;
}
