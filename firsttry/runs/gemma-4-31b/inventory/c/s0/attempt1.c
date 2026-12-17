#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>

typedef struct {
    char *sku;
    long long total;
    long long reserved;
} Sku;

typedef struct {
    char *id;
    char *sku;
    long long qty;
    bool exists; 
    bool reserved;
} Order;

Sku *skus = NULL;
int sku_cnt = 0;
Order *orders = NULL;
int ord_cnt = 0;

Sku* get_sku(const char *s) {
    for (int i = 0; i < sku_cnt; i++) if (!strcmp(skus[i].sku, s)) return &skus[i];
    return NULL;
}

Order* get_order(const char *s) {
    for (int i = 0; i < ord_cnt; i++) if (!strcmp(orders[i].id, s)) return &orders[i];
    return NULL;
}

bool valid_q(const char *s) {
    if (!s || !*s) return false;
    if (*s == '0' || *s == '-' || *s == '+') return false;
    while (*s) { if (!isdigit(*s)) return false; s++; }
    return true;
}

int main() {
    char buf[1024];
    while (fgets(buf, sizeof(buf), stdin)) {
        char *tokens[10];
        int tc = 0;
        char *p = buf;
        while (*p && tc < 10) {
            while (*p && isspace(*p)) p++;
            if (!*p) break;
            tokens[tc++] = p;
            while (*p && !isspace(*p)) p++;
            if (*p) *p++ = ' '; else break;
        }
        if (tc == 0) continue;
        for (int i = 0; i < tc; i++) {
            char *start = tokens[i];
            int len = strlen(start);
            // Find the end of the token to null-terminate it
            while (len < 1024 && start[len] && !isspace(start[len])) len++;
            start[len] = '\0';
        }

        if (strcmp(tokens[0], "ADD") == 0) {
            if (tc != 3) { printf("ERR bad command\n"); continue; }
            if (!valid_q(tokens[2])) { printf("ERR qty\n"); continue; }
            Sku *s = get_sku(tokens[1]);
            if (!s) {
                skus = realloc(skus, sizeof(Sku) * (sku_cnt + 1));
                skus[sku_cnt].sku = strdup(tokens[1]);
                skus[sku_cnt].total = 0;
                skus[sku_cnt].reserved = 0;
                s = &skus[sku_cnt++];
            }
            s->total += atoll(tokens[2]);
            printf("OK\n");
        } else if (strcmp(tokens[0], "RESERVE") == 0) {
            if (tc != 4) { printf("ERR bad command\n"); continue; }
            Order *o = get_order(tokens[1]);
            if (o) { printf("ERR order exists\n"); continue; }
            if (!valid_q(tokens[3])) { printf("ERR qty\n"); continue; }
            Sku *s = get_sku(tokens[2]);
            if (!s) { printf("ERR unknown sku\n"); continue; }
            long long q = atoll(tokens[3]);
            if (s->total - s->reserved < q) { printf("ERR insufficient\n"); continue; }
            
            orders = realloc(orders, sizeof(Order) * (ord_cnt + 1));
            orders[ord_cnt].id = strdup(tokens[1]);
            orders[ord_cnt].sku = strdup(tokens[2]);
            orders[ord_cnt].qty = q;
            orders[ord_cnt].exists = true;
            orders[ord_cnt].reserved = true;
            ord_cnt++;
            s->reserved += q;
            printf("OK\n");
        } else if (strcmp(tokens[0], "SHIP") == 0) {
            if (tc != 2) { printf("ERR bad command\n"); continue; }
            Order *o = get_order(tokens[1]);
            if (!o) { printf("ERR unknown order\n"); continue; }
            if (!o->reserved) { printf("ERR not reserved\n"); continue; }
            Sku *s = get_sku(o->sku);
            s->total -= o->qty;
            s->reserved -= o->qty;
            o->reserved = false;
            printf("OK\n");
        } else if (strcmp(tokens[0], "CANCEL") == 0) {
            if (tc != 2) { printf("ERR bad command\n"); continue; }
            Order *o = get_order(tokens[1]);
            if (!o) { printf("ERR unknown order\n"); continue; }
            if (!o->reserved) { printf("ERR not reserved\n"); continue; }
            Sku *s = get_sku(o->sku);
            s->reserved -= o->qty;
            o->reserved = false;
            printf("OK\n");
        } else if (strcmp(tokens[0], "STOCK") == 0) {
            if (tc != 2) { printf("ERR bad command\n"); continue; }
            Sku *s = get_sku(tokens[1]);
            if (!s) { printf("ERR unknown sku\n"); continue; }
            printf("%lld %lld\n", s->total - s->reserved, s->reserved);
        } else {
            printf("ERR bad command\n");
        }
    }
    return 0;
}
