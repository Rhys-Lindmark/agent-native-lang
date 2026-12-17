#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <limits.h>

#define MAX_ACCOUNTS 1000
#define NAME_LEN 32
#define LINE_LEN 128

typedef struct {
    char name[NAME_LEN];
    long balance;
} Account;

Account accounts[MAX_ACCOUNTS];
int account_count = 0;

int find_account(const char *name) {
    for (int i = 0; i < account_count; i++) {
        if (strcmp(accounts[i].name, name) == 0) {
            return i;
        }
    }
    return -1;
}

int is_positive_int(const char *s) {
    if (*s == '\0') return 0;

    while (*s) {
        if (*s < '0' || *s > '9') return 0;
        s++;
    }

    errno = 0;
    long val = strtol(s - (strlen(s)), NULL, 10);
    if (errno == ERANGE || val <= 0 || val > INT_MAX) return 0;
    return 1;
}

long parse_amount(const char *s) {
    return strtol(s, NULL, 10);
}

void print_error(const char *err) {
    printf("%s\n", err);
}

void process_command(const char *cmd) {
    char name1[NAME_LEN], name2[NAME_LEN];
    char amount_str[LINE_LEN];
    long amount;

    if (sscanf(cmd, "OPEN %s", name1) == 1) {
        if (find_account(name1) != -1) {
            print_error("ERR exists");
            return;
        }
        if (account_count >= MAX_ACCOUNTS) {
            print_error("ERR exists");
            return;
        }
        strncpy(accounts[account_count].name, name1, NAME_LEN - 1);
        accounts[account_count].balance = 0;
        account_count++;
        print_error("OK");
        return;
    }

    if (sscanf(cmd, "DEPOSIT %s %s", name1, amount_str) == 2) {
        if (!is_positive_int(amount_str)) {
            print_error("ERR amount");
            return;
        }
        amount = parse_amount(amount_str);
        int idx = find_account(name1);
        if (idx == -1) {
            print_error("ERR unknown");
            return;
        }
        accounts[idx].balance += amount;
        print_error("OK");
        return;
    }

    if (sscanf(cmd, "WITHDRAW %s %s", name1, amount_str) == 2) {
        if (!is_positive_int(amount_str)) {
            print_error("ERR amount");
            return;
        }
        amount = parse_amount(amount_str);
        int idx = find_account(name1);
        if (idx == -1) {
            print_error("ERR unknown");
            return;
        }
        if (accounts[idx].balance < amount) {
            print_error("ERR insufficient");
            return;
        }
        accounts[idx].balance -= amount;
        print_error("OK");
        return;
    }

    if (sscanf(cmd, "TRANSFER %s %s %s", name1, name2, amount_str) == 3) {
        if (!is_positive_int(amount_str)) {
            print_error("ERR amount");
            return;
        }
        amount = parse_amount(amount_str);
        if (strcmp(name1, name2) == 0) {
            print_error("ERR self");
            return;
        }
        int idx1 = find_account(name1);
        int idx2 = find_account(name2);
        if (idx1 == -1 || idx2 == -1) {
            print_error("ERR unknown");
            return;
        }
        if (accounts[idx1].balance < amount) {
            print_error("ERR insufficient");
            return;
        }
        accounts[idx1].balance -= amount;
        accounts[idx2].balance += amount;
        print_error("OK");
        return;
    }

    if (sscanf(cmd, "BALANCE %s", name1) == 1) {
        int idx = find_account(name1);
        if (idx == -1) {
            print_error("ERR unknown");
            return;
        }
        printf("%ld\n", accounts[idx].balance);
        return;
    }
}

int main() {
    char line[LINE_LEN];

    while (fgets(line, sizeof(line), stdin)) {
        if (line[0] == '\n') continue;

        line[strcspn(line, "\n")] = '\0';
        process_command(line);
    }

    long total = 0;
    for (int i = 0; i < account_count; i++) {
        total += accounts[i].balance;
    }
    printf("TOTAL %ld\n", total);

    return 0;
}
