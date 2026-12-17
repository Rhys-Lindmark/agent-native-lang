#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *name;
    long balance;
} Account;

static Account *accounts = NULL;
static size_t n_accounts = 0;
static size_t cap_accounts = 0;

static void ensure_capacity(void) {
    if (n_accounts >= cap_accounts) {
        cap_accounts = cap_accounts ? cap_accounts * 2 : 16;
        accounts = realloc(accounts, cap_accounts * sizeof(Account));
        if (!accounts) {
            perror("realloc");
            exit(1);
        }
    }
}

static int find_account(const char *name) {
    for (size_t i = 0; i < n_accounts; i++) {
        if (strcmp(accounts[i].name, name) == 0) {
            return (int)i;
        }
    }
    return -1;
}

static int add_account(const char *name) {
    ensure_capacity();
    accounts[n_accounts].name = strdup(name);
    if (!accounts[n_accounts].name) {
        perror("strdup");
        exit(1);
    }
    accounts[n_accounts].balance = 0;
    n_accounts++;
    return (int)(n_accounts - 1);
}

static int is_positive_integer(const char *s, long *out) {
    if (!s || *s == '\0') return 0;
    char *endptr;
    errno = 0;
    long val = strtol(s, &endptr, 10);
    if (errno != 0 || endptr == s || *endptr != '\0') return 0;
    if (val <= 0) return 0;
    *out = val;
    return 1;
}

int main(void) {
    char line[4096];
    
    while (fgets(line, sizeof(line), stdin)) {
        /* Remove trailing newline */
        size_t len = strlen(line);
        if (len > 0 && line[len-1] == '\n') {
            line[len-1] = '\0';
            len--;
        }
        
        /* Skip blank lines */
        if (len == 0) continue;
        
        /* Parse command and arguments */
        char *cmd = strtok(line, " \t");
        if (!cmd) continue;
        
        char *arg1 = strtok(NULL, " \t");
        char *arg2 = strtok(NULL, " \t");
        char *arg3 = strtok(NULL, " \t");
        
        if (strcmp(cmd, "OPEN") == 0) {
            if (!arg1) {
                printf("ERR unknown\n");
                continue;
            }
            const char *name = arg1;
            if (find_account(name) != -1) {
                printf("ERR exists\n");
            } else {
                add_account(name);
                printf("OK\n");
            }
        } else if (strcmp(cmd, "DEPOSIT") == 0) {
            if (!arg1 || !arg2) {
                printf("ERR unknown\n");
                continue;
            }
            const char *name = arg1;
            const char *amt_str = arg2;
            
            int idx = find_account(name);
            if (idx == -1) {
                printf("ERR unknown\n");
                continue;
            }
            
            long amt;
            if (!is_positive_integer(amt_str, &amt)) {
                printf("ERR amount\n");
                continue;
            }
            
            accounts[idx].balance += amt;
            printf("OK\n");
        } else if (strcmp(cmd, "WITHDRAW") == 0) {
            if (!arg1 || !arg2) {
                printf("ERR unknown\n");
                continue;
            }
            const char *name = arg1;
            const char *amt_str = arg2;
            
            int idx = find_account(name);
            if (idx == -1) {
                printf("ERR unknown\n");
                continue;
            }
            
            long amt;
            if (!is_positive_integer(amt_str, &amt)) {
                printf("ERR amount\n");
                continue;
            }
            
            if (accounts[idx].balance < amt) {
                printf("ERR insufficient\n");
                continue;
            }
            
            accounts[idx].balance -= amt;
            printf("OK\n");
        } else if (strcmp(cmd, "TRANSFER") == 0) {
            if (!arg1 || !arg2 || !arg3) {
                printf("ERR unknown\n");
                continue;
            }
            const char *from_name = arg1;
            const char *to_name = arg2;
            const char *amt_str = arg3;
            
            int from_idx = find_account(from_name);
            int to_idx = find_account(to_name);
            
            if (from_idx == -1 || to_idx == -1) {
                printf("ERR unknown\n");
                continue;
            }
            
            if (strcmp(from_name, to_name) == 0) {
                printf("ERR self\n");
                continue;
            }
            
            long amt;
            if (!is_positive_integer(amt_str, &amt)) {
                printf("ERR amount\n");
                continue;
            }
            
            if (accounts[from_idx].balance < amt) {
                printf("ERR insufficient\n");
                continue;
            }
            
            accounts[from_idx].balance -= amt;
            accounts[to_idx].balance += amt;
            printf("OK\n");
        } else if (strcmp(cmd, "BALANCE") == 0) {
            if (!arg1) {
                printf("ERR unknown\n");
                continue;
            }
            const char *name = arg1;
            
            int idx = find_account(name);
            if (idx == -1) {
                printf("ERR unknown\n");
                continue;
            }
            
            printf("%ld\n", accounts[idx].balance);
        } else {
            /* Unknown command - treat as error? The spec doesn't say. 
               But we should handle it gracefully. Let's just print ERR unknown or skip.
               Actually the spec says commands are OPEN, DEPOSIT, WITHDRAW, TRANSFER, BALANCE.
               If an unknown command comes in, it's not defined what to do. 
               Let's assume it won't happen or we can ignore. But to be safe: */
            printf("ERR unknown\n");
        }
    }
    
    /* Calculate total */
    long total = 0;
    for (size_t i = 0; i < n_accounts; i++) {
        total += accounts[i].balance;
    }
    printf("TOTAL %ld\n", total);
    
    /* Free memory */
    for (size_t i = 0; i < n_accounts; i++) {
        free(accounts[i].name);
    }
    free(accounts);
    
    return 0;
}
