#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <limits.h>

#define MAX_ACCOUNTS 10000
#define MAX_NAME_LEN 256

typedef struct {
    char name[MAX_NAME_LEN];
    long long balance;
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

int main(void) {
    char line[1024];
    while (fgets(line, sizeof(line), stdin)) {
        // Remove trailing newline
        line[strcspn(line, "\r\n")] = 0;
        
        // Skip blank lines
        if (line[0] == '\0' || (line[0] == ' ' && strlen(line) == 1)) {
            char *ptr = line;
            while (*ptr && (*ptr == ' ' || *ptr == '\t')) ptr++;
            if (*ptr == '\0') continue;
        }

        char cmd[MAX_NAME_LEN];
        if (sscanf(line, "%s", cmd) != 1) continue;

        if (strcmp(cmd, "OPEN") == 0) {
            char name[MAX_NAME_LEN];
            if (sscanf(line, " OPEN %s", name) != 1 && sscanf(line, "%*s %s", name) != 1) continue;
            int idx = find_account(name);
            if (idx != -1) {
                printf("ERR exists\n");
            } else {
                if (account_count < MAX_ACCOUNTS) {
                    strncpy(accounts[account_count].name, name, MAX_NAME_LEN - 1);
                    accounts[account_count].name[MAX_NAME_LEN - 1] = '\0';
                    accounts[account_count].balance = 0;
                    account_count++;
                    printf("OK\n");
                }
            }
        } else if (strcmp(cmd, "DEPOSIT") == 0) {
            char name[MAX_NAME_LEN];
            long long amt;
            if (sscanf(line, " DEPOSIT %s %lld", name, &amt) != 2 && sscanf(line, "%*s %s %lld", name, &amt) != 2) continue;
            int idx = find_account(name);
            if (idx == -1) {
                printf("ERR unknown\n");
            } else if (amt <= 0) {
                printf("ERR amount\n");
            } else {
                accounts[idx].balance += amt;
                printf("OK\n");
            }
        } else if (strcmp(cmd, "WITHDRAW") == 0) {
            char name[MAX_NAME_LEN];
            long long amt;
            if (sscanf(line, " WITHDRAW %s %lld", name, &amt) != 2 && sscanf(line, "%*s %s %lld", name, &amt) != 2) continue;
            int idx = find_account(name);
            if (idx == -1) {
                printf("ERR unknown\n");
            } else if (amt <= 0) {
                printf("ERR amount\n");
            } else if (accounts[idx].balance < amt) {
                printf("ERR insufficient\n");
            } else {
                accounts[idx].balance -= amt;
                printf("OK\n");
            }
        } else if (strcmp(cmd, "TRANSFER") == 0) {
            char from_name[MAX_NAME_LEN], to_name[MAX_NAME_LEN];
            long long amt;
            if (sscanf(line, " TRANSFER %s %s %lld", from_name, to_name, &amt) != 3 && 
                sscanf(line, "%*s %s %s %lld", from_name, to_name, &amt) != 3) continue;
            
            int idx_f = find_account(from_name);
            int idx_t = find_account(to_name);
            
            if (idx_f == -1 || idx_t == -1) {
                printf("ERR unknown\n");
            } else if (strcmp(from_name, to_name) == 0) {
                printf("ERR self\n");
            } else if (amt <= 0) {
                printf("ERR amount\n");
            } else if (accounts[idx_f].balance < amt) {
                printf("ERR insufficient\n");
            } else {
                accounts[idx_f].balance -= amt;
                accounts[idx_t].balance += amt;
                printf("OK\n");
            }
        } else if (strcmp(cmd, "BALANCE") == 0) {
            char name[MAX_NAME_LEN];
            if (sscanf(line, " BALANCE %s", name) != 1 && sscanf(line, "%*s %s", name) != 1) continue;
            int idx = find_account(name);
            if (idx == -1) {
                printf("ERR unknown\n");
            } else {
                printf("%lld\n", accounts[idx].balance);
            }
        }
    }

    long long total = 0;
    for (int i = 0; i < account_count; i++) {
        total += accounts[i].balance;
    }
    printf("TOTAL %lld\n", total);

    return 0;
}
