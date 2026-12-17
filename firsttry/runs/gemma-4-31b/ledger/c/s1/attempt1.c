#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

typedef struct {
    char name[256];
    long long balance;
} Account;

Account *accounts = NULL;
size_t account_count = 0;
size_t account_capacity = 0;

Account* find_account(const char *name) {
    for (size_t i = 0; i < account_count; i++) {
        if (strcmp(accounts[i].name, name) == 0) {
            return &accounts[i];
        }
    }
    return NULL;
}

int main(void) {
    char line[1024];
    while (fgets(line, sizeof(line), stdin)) {
        // Remove newline
        line[strcspn(line, "\n")] = 0;
        
        // Skip blank lines
        char *trimmed = line;
        while (*trimmed == ' ' || *trimmed == '\t') trimmed++;
        if (*trimmed == '\0') continue;

        char cmd[64], name1[256], name2[256];
        long long amt;
        int args = sscanf(trimmed, "%63s %255s %255s %lld", cmd, name1, name2, &amt);

        if (strcmp(cmd, "OPEN") == 0) {
            if (find_account(name1)) {
                printf("ERR exists\n");
            } else {
                if (account_count == account_capacity) {
                    account_capacity = account_capacity == 0 ? 10 : account_capacity * 2;
                    accounts = realloc(accounts, account_capacity * sizeof(Account));
                }
                strcpy(accounts[account_count].name, name1);
                accounts[account_count].balance = 0;
                account_count++;
                printf("OK\n");
            }
        } else if (strcmp(cmd, "DEPOSIT") == 0) {
            // sscanf mapping: cmd, name1, name2(amt), amt(ignored)
            // Need to handle the fact that sscanf might put the amount in name2 if only 3 tokens
            long long val;
            if (sscanf(trimmed, "%*s %*s %lld", &val) != 1) {
                printf("ERR amount\n");
            } else {
                Account *acc = find_account(name1);
                if (!acc) {
                    printf("ERR unknown\n");
                } else if (val <= 0) {
                    printf("ERR amount\n");
                } else {
                    acc->balance += val;
                    printf("OK\n");
                }
            }
        } else if (strcmp(cmd, "WITHDRAW") == 0) {
            long long val;
            if (sscanf(trimmed, "%*s %*s %lld", &val) != 1) {
                printf("ERR amount\n");
            } else {
                Account *acc = find_account(name1);
                if (!acc) {
                    printf("ERR unknown\n");
                } else if (val <= 0) {
                    printf("ERR amount\n");
                } else if (acc->balance < val) {
                    printf("ERR insufficient\n");
                } else {
                    acc->balance -= val;
                    printf("OK\n");
                }
            }
        } else if (strcmp(cmd, "TRANSFER") == 0) {
            long long val;
            // TRANSFER from to AMT
            if (sscanf(trimmed, "%*s %*s %*s %lld", &val) != 1) {
                printf("ERR amount\n");
            } else {
                Account *from = find_account(name1);
                Account *to = find_account(name2);
                if (!from || !to) {
                    printf("ERR unknown\n");
                } else if (strcmp(name1, name2) == 0) {
                    printf("ERR self\n");
                } else if (val <= 0) {
                    printf("ERR amount\n");
                } else if (from->balance < val) {
                    printf("ERR insufficient\n");
                } else {
                    from->balance -= val;
                    to->balance += val;
                    printf("OK\n");
                }
            }
        } else if (strcmp(cmd, "BALANCE") == 0) {
            Account *acc = find_account(name1);
            if (!acc) {
                printf("ERR unknown\n");
            } else {
                printf("%lld\n", acc->balance);
            }
        }
    }

    long long total = 0;
    for (size_t i = 0; i < account_count; i++) {
        total += accounts[i].balance;
    }
    printf("TOTAL %lld\n", total);

    free(accounts);
    return 0;
}
