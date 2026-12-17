#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *sku;
    long long total_stock;
    long long reserved_stock;
} Sku;

typedef struct {
    char *order_id;
    char *sku;
    long long qty;
    int status; // 0: reserved, 1: shipped/cancelled
} Order;

Sku *skus = NULL;
int sku_count = 0;
Order *orders = NULL;
int order_count = 0;

Sku *find_sku(const char *sku) {
    for (int i = 0; i < sku_count; i++) {
        if (strcmp(skus[i].sku, sku) == 0) return &skus[i];
    }
    return NULL;
}

Order *find_order(const char *oid) {
    for (int i = 0; i < order_count; i++) {
        if (strcmp(orders[i].order_id, oid) == 0) return &orders[i];
    }
    return NULL;
}

int is_valid_qty(const char *s) {
    if (!s || *s == '\0') return 0;
    if (*s == '0' || *s == '-' || *s == '+') return 0;
    for (int i = 0; s[i]; i++) {
        if (!isdigit(s[i])) return 0;
    }
    return 1;
}

int main(void) {
    char line[1024];
    while (fgets(line, sizeof(line), stdin)) {
        char *trimmed = line;
        while (*trimmed && isspace(*trimmed)) trimmed++;
        if (*trimmed == '\0') continue;

        char *tokens[10];
        int token_count = 0;
        char *ptr = trimmed;
        while (*ptr && token_count < 10) {
            while (*ptr && isspace(*ptr)) ptr++;
            if (*ptr == '\0') break;
            tokens[token_count++] = ptr;
            while (*ptr && !isspace(*ptr)) ptr++;
            if (*ptr) *ptr++ = '\0';
            else *ptr = '\0';
        }

        if (token_count == 0) continue;

        if (strcmp(tokens[0], "ADD") == 0) {
            if (token_count != 3) { printf("ERR bad command\n"); continue; }
            if (!is_valid_qty(tokens[2])) { printf("ERR qty\n"); continue; }
            long long q = atoll(tokens[2]);
            Sku *s = find_sku(tokens[1]);
            if (s) {
                s->total_stock += q;
            } else {
                skus = realloc(skus, sizeof(Sku) * (sku_count + 1));
                skus[sku_count].sku = strdup(tokens[1]);
                skus[sku_count].total_stock = q;
                skus[sku_count].reserved_stock = 0;
                sku_count++;
            }
            printf("OK\n");
        } else if (strcmp(tokens[0], "RESERVE") == 0) {
            if (token_count != 4) { printf("ERR bad command\n"); continue; }
            if (find_order(tokens[1])) { printf("ERR order exists\n"); continue; }
            if (!is_valid_qty(tokens[3])) { printf("ERR qty\n"); continue; }
            long long q = atoll(tokens[3]);
            Sku *s = find_sku(tokens[2]);
            if (!s) { printf("ERR unknown sku\n"); continue; }
            if (s->total_stock - s->reserved_stock < q) { printf("ERR insufficient\n"); continue; }
            
            orders = realloc(orders, sizeof(Order) * (order_count + 1));
            orders[order_count].order_id = strdup(tokens[1]);
            orders[order_count].sku = strdup(tokens[2]);
            orders[order_count].qty = q;
            orders[order_count].status = 0;
            order_count++;
            s->reserved_stock += q;
            printf("OK\n");
        } else if (strcmp(tokens[0], "SHIP") == 0) {
            if (token_count != 2) { printf("ERR bad command\n"); continue; }
            Order *o = find_order(tokens[1]);
            if (!o) { printf("ERR unknown order\n"); continue; }
            if (o->status != 0) { printf("ERR not reserved\n"); continue; }
            Sku *s = find_sku(o->sku);
            s->total_stock -= o->qty;
            s->reserved_stock -= o->qty;
            o->status = 1;
            printf("OK\n");
        } else if (strcmp(tokens[0], "CANCEL") == 0) {
            if (token_count != 2) { printf("ERR bad command\n"); continue; }
            Order *o = find_order(tokens[1]);
            if (!o) { printf("ERR unknown order\n"); continue; }
            if (o->status != 0) { printf("ERR not reserved\n"); continue; }
            Sku *s = find_sku(o->sku);
            s->reserved_stock -= o->qty;
            o->status = 1;
            printf("OK\n");
        } else if (strcmp(tokens[0], "STOCK") == 0) {
            if (token_count != 2) { printf("ERR bad command\n"); continue; }
            Sku *s = find_sku(tokens[1]);
            if (!s) { printf("ERR unknown sku\n"); continue; }
            printf("%lld %lld\n", s->total_stock - s->reserved_stock, s->reserved_stock);
        } else {
            printf("ERR bad command\n");
        }
    }
    return 0;
}

