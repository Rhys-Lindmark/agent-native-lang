#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <limits.h>

typedef struct Account {
    char *name;
    int balance;
    struct Account *next;
} Account;

static Account *accounts = NULL;

static Account *find_account(const char *name) {
    for (Account *acc = accounts; acc != NULL; acc = acc->next) {
        if (strcmp(acc->name, name) == 0) {
            return acc;
        }
    }
    return NULL;
}

static int parse_amount(const char *s, int *amt) {
    char *endp = NULL;
    long val = strtol(s, &endp, 10);
    if (endp == s || *endp != '\0') return 0; // not an integer
    if (val <= 0 || val > INT_MAX) return 0;   // not positive or too big
    *amt = (int)val;
    return 1;
}

static void free_accounts(void) {
    Account *acc = accounts;
    while (acc != NULL) {
        Account *next = acc->next;
        free(acc->name);
        free(acc);
        acc = next;
    }
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t len;

    while ((len = getline(&line, &cap, stdin)) != -1) {
        if (len == 0 || line[0] == '\n') continue;

        // Remove trailing newline
        if (line[len - 1] == '\n') line[len - 1] = '\0';

        char *tok = strtok(line, " ");
        if (tok == NULL) continue;

        if (strcmp(tok, "OPEN") == 0) {
            char *name = strtok(NULL, " ");
            if (!name) {
                puts("ERR unknown");
                continue;
            }
            if (find_account(name)) {
                puts("ERR exists");
                continue;
            }
            Account *acc = malloc(sizeof(Account));
            if (!acc) { free(line); free_accounts(); return 0; }
            acc->name = strdup(name);
            if (!acc->name) { free(acc); free(line); free_accounts(); return 0; }
            acc->balance = 0;
            acc->next = accounts;
            accounts = acc;
            puts("OK");
        } else if (strcmp(tok, "DEPOSIT") == 0) {
            char *name = strtok(NULL, " ");
            char *amt_str = strtok(NULL, " ");
            if (!name || !amt_str) {
                puts("ERR unknown");
                continue;
            }
            int amt;
            if (!parse_amount(amt_str, &amt)) {
                puts("ERR amount");
                continue;
            }
            Account *acc = find_account(name);
            if (!acc) {
                puts("ERR unknown");
                continue;
            }
            acc->balance += amt;
            puts("OK");
        } else if (strcmp(tok, "WITHDRAW") == 0) {
            char *name = strtok(NULL, " ");
            char *amt_str = strtok(NULL, " ");
            if (!name || !amt_str) {
                puts("ERR unknown");
                continue;
            }
            int amt;
            if (!parse_amount(amt_str, &amt)) {
                puts("ERR amount");
                continue;
            }
            Account *acc = find_account(name);
            if (!acc || acc->balance < amt) {
                puts("ERR insufficient");
                continue;
            }
            acc->balance -= amt;
            puts("OK");
        } else if (strcmp(tok, "TRANSFER") == 0) {
            char *from_name = strtok(NULL, " ");
            char *to_name = strtok(NULL, " ");
            char *amt_str = strtok(NULL, " ");
            if (!from_name || !to_name || !amt_str) {
                puts("ERR unknown");
                continue;
            }
            int amt;
            if (!parse_amount(amt_str, &amt)) {
                puts("ERR amount");
                continue;
            }
            if (strcmp(from_name, to_name) == 0) {
                puts("ERR self");
                continue;
            }
            Account *from = find_account(from_name);
            Account *to = find_account(to_name);
            if (!from || !to) {
                puts("ERR unknown");
                continue;
            }
            if (from->balance < amt) {
                puts("ERR insufficient");
                continue;
            }
            from->balance -= amt;
            to->balance += amt;
            puts("OK");
        } else if (strcmp(tok, "BALANCE") == 0) {
            char *name = strtok(NULL, " ");
            if (!name) {
                puts("ERR unknown");
                continue;
            }
            Account *acc = find_account(name);
            if (!acc) {
                puts("ERR unknown");
                continue;
            }
            printf("%d\n", acc->balance);
        } else {
            // Unknown command
            puts("ERR unknown");
        }
    }

    free(line);
    int total = 0;
    for (Account *acc = accounts; acc != NULL; acc = acc->next) {
        total += acc->balance;
    }
    printf("TOTAL %d\n", total);
    free_accounts();
    return 0;
}
