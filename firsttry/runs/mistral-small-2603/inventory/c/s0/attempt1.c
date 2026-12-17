#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

#define MAX_SKU 64
#define MAX_ORDER 64
#define MAX_LINE 256

typedef struct {
    char sku[MAX_SKU];
    int total;
    int reserved;
} StockItem;

typedef struct {
    char order[MAX_ORDER];
    char sku[MAX_SKU];
    int qty;
    bool shipped;
} Reservation;

StockItem stock[1024];
Reservation reservations[1024];
int stock_count = 0;
int reservation_count = 0;

bool is_valid_qty(const char *s) {
    if (*s == '\0') return false;
    for (int i = 0; s[i]; i++) {
        if (s[i] < '0' || s[i] > '9') return false;
    }
    return true;
}

StockItem* find_sku(const char *sku) {
    for (int i = 0; i < stock_count; i++) {
        if (strcmp(stock[i].sku, sku) == 0) {
            return &stock[i];
        }
    }
    return NULL;
}

Reservation* find_order(const char *order) {
    for (int i = 0; i < reservation_count; i++) {
        if (strcmp(reservations[i].order, order) == 0) {
            return &reservations[i];
        }
    }
    return NULL;
}

void add_sku(const char *sku, int qty) {
    StockItem *item = find_sku(sku);
    if (item) {
        item->total += qty;
    } else {
        strcpy(stock[stock_count].sku, sku);
        stock[stock_count].total = qty;
        stock[stock_count].reserved = 0;
        stock_count++;
    }
}

int main() {
    char line[MAX_LINE];

    while (fgets(line, sizeof(line), stdin)) {
        if (line[0] == '\n' || line[0] == '\r') continue;

        char cmd[MAX_LINE];
        if (sscanf(line, "%s", cmd) != 1) {
            printf("ERR bad command\n");
            continue;
        }

        if (strcmp(cmd, "ADD") == 0) {
            char sku[MAX_SKU];
            char qty_str[MAX_LINE];
            if (sscanf(line, "ADD %s %s", sku, qty_str) != 2) {
                printf("ERR bad command\n");
                continue;
            }

            if (!is_valid_qty(qty_str)) {
                printf("ERR qty\n");
                continue;
            }

            int qty = atoi(qty_str);
            if (qty <= 0) {
                printf("ERR qty\n");
                continue;
            }

            add_sku(sku, qty);
            printf("OK\n");

        } else if (strcmp(cmd, "RESERVE") == 0) {
            char order[MAX_ORDER];
            char sku[MAX_SKU];
            char qty_str[MAX_LINE];
            if (sscanf(line, "RESERVE %s %s %s", order, sku, qty_str) != 3) {
                printf("ERR bad command\n");
                continue;
            }

            if (find_order(order) != NULL) {
                printf("ERR order exists\n");
                continue;
            }

            if (!is_valid_qty(qty_str)) {
                printf("ERR qty\n");
                continue;
            }

            int qty = atoi(qty_str);
            if (qty <= 0) {
                printf("ERR qty\n");
                continue;
            }

            StockItem *item = find_sku(sku);
            if (!item) {
                printf("ERR unknown sku\n");
                continue;
            }

            if (qty > (item->total - item->reserved)) {
                printf("ERR insufficient\n");
                continue;
            }

            strcpy(reservations[reservation_count].order, order);
            strcpy(reservations[reservation_count].sku, sku);
            reservations[reservation_count].qty = qty;
            reservations[reservation_count].shipped = false;
            item->reserved += qty;
            reservation_count++;
            printf("OK\n");

        } else if (strcmp(cmd, "SHIP") == 0) {
            char order[MAX_ORDER];
            if (sscanf(line, "SHIP %s", order) != 1) {
                printf("ERR bad command\n");
                continue;
            }

            Reservation *res = find_order(order);
            if (!res) {
                printf("ERR unknown order\n");
                continue;
            }

            if (res->shipped) {
                printf("ERR not reserved\n");
                continue;
            }

            StockItem *item = find_sku(res->sku);
            if (item) {
                item->reserved -= res->qty;
                item->total -= res->qty;
            }
            res->shipped = true;
            printf("OK\n");

        } else if (strcmp(cmd, "CANCEL") == 0) {
            char order[MAX_ORDER];
            if (sscanf(line, "CANCEL %s", order) != 1) {
                printf("ERR bad command\n");
                continue;
            }

            Reservation *res = find_order(order);
            if (!res) {
                printf("ERR unknown order\n");
                continue;
            }

            if (res->shipped) {
                printf("ERR not reserved\n");
                continue;
            }

            StockItem *item = find_sku(res->sku);
            if (item) {
                item->reserved -= res->qty;
            }
            printf("OK\n");

        } else if (strcmp(cmd, "STOCK") == 0) {
            char sku[MAX_SKU];
            if (sscanf(line, "STOCK %s", sku) != 1) {
                printf("ERR bad command\n");
                continue;
            }

            StockItem *item = find_sku(sku);
            if (!item) {
                printf("ERR unknown sku\n");
                continue;
            }

            printf("%d %d\n", item->total - item->reserved, item->reserved);

        } else {
            printf("ERR bad command\n");
        }
    }

    return 0;
}
