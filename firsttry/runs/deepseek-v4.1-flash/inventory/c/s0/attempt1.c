#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_SKUS 100000
#define MAX_ORDERS 100000
#define MAX_LINE 4096

typedef struct {
    char sku[64];
    long long stock;
    long long reserved;
    int used;
} Sku;

typedef struct {
    char id[64];
    char sku[64];
    long long qty;
    int state; /* 0 = unused, 1 = reserved, 2 = shipped, 3 = cancelled */
} Order;

static Sku skus[MAX_SKUS];
static int sku_count = 0;
static Order orders[MAX_ORDERS];
static int order_count = 0;

static int find_sku(const char *name) {
    for (int i = 0; i < sku_count; i++) {
        if (strcmp(skus[i].sku, name) == 0) return i;
    }
    return -1;
}

static int find_order(const char *id) {
    for (int i = 0; i < order_count; i++) {
        if (strcmp(orders[i].id, id) == 0) return i;
    }
    return -1;
}

static int valid_qty(const char *s) {
    if (!s || !*s) return 0;
    if (s[0] == '0') return 0;
    if (s[0] == '+' || s[0] == '-') return 0;
    for (const char *p = s; *p; p++) {
        if (!isdigit((unsigned char)*p)) return 0;
    }
    return 1;
}

static long long parse_qty(const char *s) {
    long long v = 0;
    for (const char *p = s; *p; p++) v = v * 10 + (*p - '0');
    return v;
}

int main(void) {
    char line[MAX_LINE];
    while (fgets(line, sizeof(line), stdin)) {
        /* strip newline */
        size_t len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }
        /* tokenize */
        char *tokens[8];
        int nt = 0;
        char *p = line;
        while (*p && nt < 8) {
            while (*p == ' ' || *p == '\t') p++;
            if (!*p) break;
            tokens[nt++] = p;
            while (*p && *p != ' ' && *p != '\t') p++;
            if (*p) *p++ = '\0';
        }
        if (nt == 0) continue;

        const char *cmd = tokens[0];

        if (strcmp(cmd, "ADD") == 0) {
            if (nt != 3) { printf("ERR bad command\n"); continue; }
            if (!valid_qty(tokens[2])) { printf("ERR qty\n"); continue; }
            long long q = parse_qty(tokens[2]);
            int idx = find_sku(tokens[1]);
            if (idx < 0) {
                if (sku_count >= MAX_SKUS) { printf("ERR bad command\n"); continue; }
                idx = sku_count++;
                strncpy(skus[idx].sku, tokens[1], sizeof(skus[idx].sku) - 1);
                skus[idx].sku[sizeof(skus[idx].sku)-1] = '\0';
                skus[idx].stock = 0;
                skus[idx].reserved = 0;
            }
            skus[idx].stock += q;
            printf("OK\n");
        } else if (strcmp(cmd, "RESERVE") == 0) {
            if (nt != 4) { printf("ERR bad command\n"); continue; }
            if (find_order(tokens[1]) >= 0) { printf("ERR order exists\n"); continue; }
            if (!valid_qty(tokens[3])) { printf("ERR qty\n"); continue; }
            long long q = parse_qty(tokens[3]);
            int sidx = find_sku(tokens[2]);
            if (sidx < 0) { printf("ERR unknown sku\n"); continue; }
            long long avail = skus[sidx].stock - skus[sidx].reserved;
            if (q > avail) { printf("ERR insufficient\n"); continue; }
            if (order_count >= MAX_ORDERS) { printf("ERR bad command\n"); continue; }
            int oidx = order_count++;
            strncpy(orders[oidx].id, tokens[1], sizeof(orders[oidx].id) - 1);
            orders[oidx].id[sizeof(orders[oidx].id)-1] = '\0';
            strncpy(orders[oidx].sku, tokens[2], sizeof(orders[oidx].sku) - 1);
            orders[oidx].sku[sizeof(orders[oidx].sku)-1] = '\0';
            orders[oidx].qty = q;
            orders[oidx].state = 1;
            skus[sidx].reserved += q;
            printf("OK\n");
        } else if (strcmp(cmd, "SHIP") == 0) {
            if (nt != 2) { printf("ERR bad command\n"); continue; }
            int oidx = find_order(tokens[1]);
            if (oidx < 0) { printf("ERR unknown order\n"); continue; }
            if (orders[oidx].state != 1) { printf("ERR not reserved\n"); continue; }
            int sidx = find_sku(orders[oidx].sku);
            /* sidx should exist */
            if (sidx >= 0) {
                skus[sidx].stock -= orders[oidx].qty;
                skus[sidx].reserved -= orders[oidx].qty;
            }
            orders[oidx].state = 2;
            printf("OK\n");
        } else if (strcmp(cmd, "CANCEL") == 0) {
            if (nt != 2) { printf("ERR bad command\n"); continue; }
            int oidx = find_order(tokens[1]);
            if (oidx < 0) { printf("ERR unknown order\n"); continue; }
            if (orders[oidx].state != 1) { printf("ERR not reserved\n"); continue; }
            int sidx = find_sku(orders[oidx].sku);
            if (sidx >= 0) {
                skus[sidx].reserved -= orders[oidx].qty;
            }
            orders[oidx].state = 3;
            printf("OK\n");
        } else if (strcmp(cmd, "STOCK") == 0) {
            if (nt != 2) { printf("ERR bad command\n"); continue; }
            int sidx = find_sku(tokens[1]);
            if (sidx < 0) { printf("ERR unknown sku\n"); continue; }
            long long avail = skus[sidx].stock - skus[sidx].reserved;
            printf("%lld %lld\n", avail, skus[sidx].reserved);
        } else {
            printf("ERR bad command\n");
        }
    }
    return 0;
}
