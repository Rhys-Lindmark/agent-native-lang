#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char *name;
    long long balance;
} Account;

static Account *accounts = NULL;
static size_t account_count = 0;
static size_t account_cap = 0;

static Account *find_account(const char *name) {
    for (size_t i = 0; i < account_count; i++) {
        if (strcmp(accounts[i].name, name) == 0) {
            return &accounts[i];
        }
    }
    return NULL;
}

static void add_account(const char *name) {
    if (account_count == account_cap) {
        account_cap = account_cap ? account_cap * 2 : 8;
        accounts = realloc(accounts, account_cap * sizeof(Account));
    }
    size_t len = strlen(name);
    accounts[account_count].name = malloc(len + 1);
    memcpy(accounts[account_count].name, name, len + 1);
    accounts[account_count].balance = 0;
    account_count++;
}

static int parse_amount(const char *s, long long *out) {
    if (s == NULL || *s == '\0') return 0;
    char *end = NULL;
    long long v = strtoll(s, &end, 10);
    if (end == s || *end != '\0') return 0;
    if (v <= 0) return 0;
    *out = v;
    return 1;
}

int main(void) {
    char *line = NULL;
    size_t line_cap = 0;
    ssize_t nread;

    while ((nread = getline(&line, &line_cap, stdin)) != -1) {
        // strip newline
        while (nread > 0 && (line[nread - 1] == '\n' || line[nread - 1] == '\r')) {
            line[--nread] = '\0';
        }
        // skip blank lines
        if (nread == 0) continue;

        // tokenize
        char *tokens[4];
        int tok_count = 0;
        char *saveptr = NULL;
        char *tok = strtok_r(line, " \t", &saveptr);
        while (tok != NULL && tok_count < 4) {
            tokens[tok_count++] = tok;
            tok = strtok_r(NULL, " \t", &saveptr);
        }
        if (tok_count == 0) continue;

        const char *cmd = tokens[0];

        if (strcmp(cmd, "OPEN") == 0) {
            if (tok_count != 2) { printf("ERR unknown\n"); continue; }
            const char *name = tokens[1];
            if (find_account(name)) {
                printf("ERR exists\n");
            } else {
                add_account(name);
                printf("OK\n");
            }
        } else if (strcmp(cmd, "DEPOSIT") == 0) {
            if (tok_count != 3) { printf("ERR unknown\n"); continue; }
            const char *name = tokens[1];
            long long amt;
            Account *acc = find_account(name);
            if (!acc) {
                printf("ERR unknown\n");
            } else if (!parse_amount(tokens[2], &amt)) {
                printf("ERR amount\n");
            } else {
                acc->balance += amt;
                printf("OK\n");
            }
        } else if (strcmp(cmd, "WITHDRAW") == 0) {
            if (tok_count != 3) { printf("ERR unknown\n"); continue; }
            const char *name = tokens[1];
            long long amt;
            Account *acc = find_account(name);
            if (!acc) {
                printf("ERR unknown\n");
            } else if (!parse_amount(tokens[2], &amt)) {
                printf("ERR amount\n");
            } else if (amt > acc->balance) {
                printf("ERR insufficient\n");
            } else {
                acc->balance -= amt;
                printf("OK\n");
            }
        } else if (strcmp(cmd, "TRANSFER") == 0) {
            if (tok_count != 4) { printf("ERR unknown\n"); continue; }
            const char *from = tokens[1];
            const char *to = tokens[2];
            long long amt;
            Account *fa = find_account(from);
            Account *ta = find_account(to);
            if (!fa || !ta) {
                printf("ERR unknown\n");
            } else if (strcmp(from, to) == 0) {
                printf("ERR self\n");
            } else if (!parse_amount(tokens[3], &amt)) {
                printf("ERR amount\n");
            } else if (amt > fa->balance) {
                printf("ERR insufficient\n");
            } else {
                fa->balance -= amt;
                ta->balance += amt;
                printf("OK\n");
            }
        } else if (strcmp(cmd, "BALANCE") == 0) {
            if (tok_count != 2) { printf("ERR unknown\n"); continue; }
            Account *acc = find_account(tokens[1]);
            if (!acc) {
                printf("ERR unknown\n");
            } else {
                printf("%lld\n", acc->balance);
            }
        } else {
            printf("ERR unknown\n");
        }
    }

    long long total = 0;
    for (size_t i = 0; i < account_count; i++) {
        total += accounts[i].balance;
    }
    printf("TOTAL %lld\n", total);

    for (size_t i = 0; i < account_count; i++) {
        free(accounts[i].name);
    }
    free(accounts);
    free(line);
    return 0;
}
