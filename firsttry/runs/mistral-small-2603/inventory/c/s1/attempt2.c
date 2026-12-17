#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

#define MAX_SKUS 1024
#define MAX_ORDERS 1024
#define MAX_LINE 1024

typedef struct {
    char *name;
    int stock;
    int reserved;
} SKU;

typedef struct {
    char *id;
    char *sku;
    int qty;
    bool shipped;
} Order;

SKU skus[MAX_SKUS];
Order orders[MAX_ORDERS];
int sku_count = 0;
int order_count = 0;

bool is_valid_qty(const char *s) {
    if (s == NULL || s[0] == '\0') return false;
    for (int i = 0; s[i]; i++) {
        if (s[i] < '0' || s[i] > '9') return false;
    }
    if (s[0] == '0' && s[1] != '\0') return false;
    return true;
}

bool is_positive_int(const char *s) {
    if (s == NULL || s[0] == '\0') return false;
    if (s[0] == '0' && s[1] != '\0') return false;
    for (int i = 0; s[i]; i++) {
        if (s[i] < '0' || s[i] > '9') return false;
    }
    return true;
}

SKU *find_sku(const char *name) {
    for (int i = 0; i < sku_count; i++) {
        if (strcmp(skus[i].name, name) == 0) {
            return &skus[i];
        }
    }
    return NULL;
}

Order *find_order(const char *id) {
    for (int i = 0; i < order_count; i++) {
        if (strcmp(orders[i].id, id) == 0) {
            return &orders[i];
        }
    }
    return NULL;
}

void add_sku(const char *name, int qty) {
    SKU *sku = find_sku(name);
    if (sku) {
        sku->stock += qty;
    } else {
        skus[sku_count].name = strdup(name);
        skus[sku_count].stock = qty;
        skus[sku_count].reserved = 0;
        sku_count++;
    }
}

bool add_order(const char *id) {
    if (find_order(id)) {
        return false;
    }
    orders[order_count].id = strdup(id);
    orders[order_count].shipped = false;
    order_count++;
    return true;
}

bool reserve_order(const char *order_id, const char *sku_name, int qty) {
    Order *order = find_order(order_id);
    if (!order) return false;

    SKU *sku = find_sku(sku_name);
    if (!sku || sku->stock < qty) return false;

    sku->reserved += qty;
    sku->stock -= qty;
    order->sku = strdup(sku_name);
    order->qty = qty;
    return true;
}

bool ship_order(const char *order_id) {
    Order *order = find_order(order_id);
    if (!order || order->shipped) return false;

    order->shipped = true;
    return true;
}

bool cancel_order(const char *order_id) {
    Order *order = find_order(order_id);
    if (!order || order->shipped) return false;

    SKU *sku = find_sku(order->sku);
    if (sku) {
        sku->reserved -= order->qty;
        sku->stock += order->qty;
    }
    order->shipped = true; // Mark as cancelled
    return true;
}

void print_stock(const char *sku_name) {
    SKU *sku = find_sku(sku_name);
    if (!sku) {
        printf("ERR unknown sku\n");
        return;
    }
    int available = sku->stock;
    int reserved = sku->reserved;
    printf("%d %d\n", available, reserved);
}

int main() {
    char line[MAX_LINE];
    while (fgets(line, sizeof(line), stdin)) {
        if (line[0] == '\n' || line[0] == '\r') continue;

        char *tokens[MAX_LINE / 2];
        int token_count = 0;
        char *token = strtok(line, " \n\r");
        while (token != NULL && token_count < MAX_LINE / 2) {
            tokens[token_count++] = token;
            token = strtok(NULL, " \n\r");
        }

        if (token_count == 0) continue;

        if (strcmp(tokens[0], "ADD") == 0) {
            if (token_count != 3) {
                printf("ERR bad command\n");
                continue;
            }
            if (!is_positive_int(tokens[2])) {
                printf("ERR qty\n");
                continue;
            }
            int qty = atoi(tokens[2]);
            add_sku(tokens[1], qty);
            printf("OK\n");
        } else if (strcmp(tokens[0], "RESERVE") == 0) {
            if (token_count != 4) {
                printf("ERR bad command\n");
                continue;
            }
            if (!add_order(tokens[1])) {
                printf("ERR order exists\n");
                continue;
            }
            if (!is_positive_int(tokens[3])) {
                printf("ERR qty\n");
                continue;
            }
            int qty = atoi(tokens[3]);
            if (!find_sku(tokens[2])) {
                printf("ERR unknown sku\n");
                continue;
            }
            if (!reserve_order(tokens[1], tokens[2], qty)) {
                printf("ERR insufficient\n");
                continue;
            }
            printf("OK\n");
        } else if (strcmp(tokens[0], "SHIP") == 0) {
            if (token_count != 2) {
                printf("ERR bad command\n");
                continue;
            }
            Order *order = find_order(tokens[1]);
            if (!order) {
                printf("ERR unknown order\n");
                continue;
            }
            if (!order->shipped) {
                SKU *sku = find_sku(order->sku);
                if (sku) {
                    sku->stock += order->qty;
                }
                order->shipped = true;
            } else {
                printf("ERR not reserved\n");
                continue;
            }
            printf("OK\n");
        } else if (strcmp(tokens[0], "CANCEL") == 0) {
            if (token_count != 2) {
                printf("ERR bad command\n");
                continue;
            }
            Order *order = find_order(tokens[1]);
            if (!order) {
                printf("ERR unknown order\n");
                continue;
            }
            if (!cancel_order(tokens[1])) {
                printf("ERR not reserved\n");
                continue;
            }
            printf("OK\n");
        } else if (strcmp(tokens[0], "STOCK") == 0) {
            if (token_count != 2) {
                printf("ERR bad command\n");
                continue;
            }
            if (!find_sku(tokens[1])) {
                printf("ERR unknown sku\n");
                continue;
            }
            print_stock(tokens[1]);
        } else {
            printf("ERR bad command\n");
        }
    }
    return 0;
}
