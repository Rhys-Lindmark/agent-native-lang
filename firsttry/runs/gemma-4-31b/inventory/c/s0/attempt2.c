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
    bool reserved;
} Order;

Sku *skus = NULL;
int sku_cnt = 0;
Order *orders = NULL;
int ord_cnt = 0;

Sku* get_sku(const char *s) {
    for (int i = 0; i < sku_cnt; i++) if (strcmp(skus[i].sku, s) == 0) return &skus[i];
    return NULL;
}

Order* get_order(const char *s) {
    for (int i = 0; i < ord_cnt; i++) if (strcmp(orders[i].id, s) == 0) return &orders[i];
    return NULL;
}

bool valid_q(const char *s) {
    if (!s || !*s) return false;
    if (*s == '0' || *s == '-' || *s == '+') return false;
    while (*s) {
        if (!isdigit((unsigned char)*s)) return false;
        s++;
    }
    return true;
}

int main(void) {
    char buf[1024];
    while (fgets(buf, sizeof(buf), stdin)) {
        char *tokens[10];
        int tc = 0;
        char *p = buf;

        // Skip leading whitespace
        while (*p && isspace((unsigned char)*p)) p++;
        if (*p == '\0') continue;

        // Tokenize the line
        while (*p && tc < 10) {
            if (isspace((unsigned char)*p)) {
                p++;
                while (*p && isspace((unsigned char)*p)) p++;
                if (*p == '\0') break;
            }
            tokens[tc++] = p;
            while (*p && !isspace((unsigned char)*p)) p++;
            if (*p) {
                char temp = *p;
                *p = '\0';
                // we don't restore temp because we just move p forward
                p++;
            }
        }
        // Clean up trailing newline if it was the last token
        if (tc > 0) {
            size_t len = strlen(tokens[tc-1]);
            if (len > 0 && tokens[tc-1][len-1] == '\n') tokens[tc-1][len-1] = '\0';
            if (len > 1 && tokens[tc-1][len-2] == '\r') tokens[tc-1][len-2] = '\0';
        }

        if (tc == 0) continue;

        if (strcmp(tokens[0], "ADD") == 0) {
            if (tc != 3) { printf("ERR bad command\n"); }
            else if (!valid_q(tokens[2])) { printf("ERR qty\n"); }
            else {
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
            }
        } else if (strcmp(tokens[0], "RESERVE") == 0) {
            if (tc != 4) { printf("ERR bad command\n"); }
            else {
                Order *o = get_order(tokens[1]);
                if (o) { printf("ERR order exists\n"); }
                else if (!valid_q(tokens[3])) { printf("ERR qty\n"); }
                else {
                    Sku *s = get_sku(tokens[2]);
                    if (!s) { printf("ERR unknown sku\n"); }
                    else {
                        long long q = atoll(tokens[3]);
                        if (s->total - s->reserved < q) { printf("ERR insufficient\n"); }
                        else {
                            orders = realloc(orders, sizeof(Order) * (ord_cnt + 1));
                            orders[ord_cnt].id = strdup(tokens[1]);
                            orders[ord_cnt].sku = strdup(tokens[2]);
                            orders[ord_cnt].qty = q;
                            orders[ord_cnt].reserved = true;
                            ord_cnt++;
                            s->reserved += q;
                            printf("OK\n");
                        }
                    }
                }
            }
        } else if (strcmp(tokens[0], "SHIP") == 0) {
            if (tc != 2) { printf("ERR bad command\n"); }
            else {
                Order *o = get_order(tokens[1]);
                if (!o) { printf("ERR unknown order\n"); }
                else if (!o->reserved) { printf("ERR not reserved\n"); }
                else {
                    Sku *s = get_sku(o->sku);
                    s->total -= o->qty;
                    s->reserved -= o->qty;
                    o->reserved = false;
                    printf("OK\n");
                }
            }
        } else if (strcmp(tokens[0], "CANCEL") == 0) {
            if (tc != 2) { printf("ERR bad command\n"); }
            else {
                Order *o = get_order(tokens[1]);
                if (!o) { printf("ERR unknown order\n"); }
                else if (!o->reserved) { printf("ERR not reserved\n"); }
                else {
                    Sku *s = get_sku(o->sku);
                    s->reserved -= o->qty;
                    o->reserved = false;
                    printf("OK\n");
                }
            }
        } else if (strcmp(tokens[0], "STOCK") == 0) {
            if (tc != 2) { printf("ERR bad command\n"); }
            else {
                Sku *s = get_sku(tokens[1]);
                if (!s) { printf("ERR unknown sku\n"); }
                else {
                    printf("%lld %lld\n", s->total - s->reserved, s->reserved);
                }
            }
        } else {
            printf("ERR bad command\n");
        }
    }
    return 0;
}

