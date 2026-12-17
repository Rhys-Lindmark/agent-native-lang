#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <errno.h>
#include <limits.h>

#define MAX_ACCOUNTS 100000
#define MAX_NAME 256

typedef struct {
    char *name;
    long long balance;
} Account;

static Account *accounts = NULL;
static int account_count = 0;
static int account_cap = 0;

static int find_account(const char *name) {
    for (int i = 0; i < account_count; i++) {
        if (strcmp(accounts[i].name, name) == 0)
            return i;
    }
    return -1;
}

static int add_account(const char *name) {
    if (account_count >= account_cap) {
        int newcap = account_cap ? account_cap * 2 : 16;
        Account *na = realloc(accounts, (size_t)newcap * sizeof(Account));
        if (!na) {
            fprintf(stderr, "out of memory\n");
            exit(1);
        }
        accounts = na;
        account_cap = newcap;
    }
    accounts[account_count].name = strdup(name);
    if (!accounts[account_count].name) {
        fprintf(stderr, "out of memory\n");
        exit(1);
    }
    accounts[account_count].balance = 0;
    account_count++;
    return 0;
}

/* Parse AMT: must be a positive integer token, representable in long long. */
static int parse_amount(const char *tok, long long *out) {
    if (!tok || !*tok) return 0;
    const char *p = tok;
    if (*p == '+') p++;
    if (!*p) return 0;
    for (const char *q = p; *q; q++) {
        if (!isdigit((unsigned char)*q)) return 0;
    }
    errno = 0;
    char *end = NULL;
    long long v = strtoll(p, &end, 10);
    if (errno == ERANGE) return 0;
    if (end == p || *end != '\0') return 0;
    if (v <= 0) return 0;
    *out = v;
    return 1;
}

int main(void) {
    char *line = NULL;
    size_t linecap = 0;
    ssize_t linelen;

    while ((linelen = getline(&line, &linecap, stdin)) != -1) {
        /* Strip trailing newline / carriage return */
        while (linelen > 0 && (line[linelen - 1] == '\n' || line[linelen - 1] == '\r')) {
            line[--linelen] = '\0';
        }
        if (linelen == 0) continue;

        /* Tokenize by whitespace */
        char *tokens[8];
        int ntokens = 0;
        char *saveptr = NULL;
        char *tok = strtok_r(line, " \t", &saveptr);
        while (tok && ntokens < 8) {
            tokens[ntokens++] = tok;
            tok = strtok_r(NULL, " \t", &saveptr);
        }
        if (ntokens == 0) continue;

        const char *cmd = tokens[0];

        if (strcmp(cmd, "OPEN") == 0) {
            if (ntokens != 2) { printf("ERR unknown\n"); continue; }
            const char *name = tokens[1];
            if (find_account(name) >= 0) {
                printf("ERR exists\n");
            } else {
                add_account(name);
                printf("OK\n");
            }
        } else if (strcmp(cmd, "DEPOSIT") == 0) {
            if (ntokens != 3) { printf("ERR unknown\n"); continue; }
            const char *name = tokens[1];
            int idx = find_account(name);
            if (idx < 0) { printf("ERR unknown\n"); continue; }
            long long amt;
            if (!parse_amount(tokens[2], &amt)) { printf("ERR amount\n"); continue; }
            accounts[idx].balance += amt;
            printf("OK\n");
        } else if (strcmp(cmd, "WITHDRAW") == 0) {
            if (ntokens != 3) { printf("ERR unknown\n"); continue; }
            const char *name = tokens[1];
            int idx = find_account(name);
            if (idx < 0) { printf("ERR unknown\n"); continue; }
            long long amt;
            if (!parse_amount(tokens[2], &amt)) { printf("ERR amount\n"); continue; }
            if (accounts[idx].balance < amt) { printf("ERR insufficient\n"); continue; }
            accounts[idx].balance -= amt;
            printf("OK\n");
        } else if (strcmp(cmd, "TRANSFER") == 0) {
            if (ntokens != 4) { printf("ERR unknown\n"); continue; }
            const char *from = tokens[1];
            const char *to = tokens[2];
            int fi = find_account(from);
            int ti = find_account(to);
            if (fi < 0 || ti < 0) { printf("ERR unknown\n"); continue; }
            if (strcmp(from, to) == 0) { printf("ERR self\n"); continue; }
            long long amt;
            if (!parse_amount(tokens[3], &amt)) { printf("ERR amount\n"); continue; }
            if (accounts[fi].balance < amt) { printf("ERR insufficient\n"); continue; }
            accounts[fi].balance -= amt;
            accounts[ti].balance += amt;
            printf("OK\n");
        } else if (strcmp(cmd, "BALANCE") == 0) {
            if (ntokens != 2) { printf("ERR unknown\n"); continue; }
            int idx = find_account(tokens[1]);
            if (idx < 0) { printf("ERR unknown\n"); continue; }
            printf("%lld\n", accounts[idx].balance);
        } else {
            printf("ERR unknown\n");
        }
    }

    long long total = 0;
    for (int i = 0; i < account_count; i++) total += accounts[i].balance;
    printf("TOTAL %lld\n", total);

    free(line);
    for (int i = 0; i < account_count; i++) free(accounts[i].name);
    free(accounts);
    return 0;
}
