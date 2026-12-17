#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <errno.h>
#include <limits.h>

/* Maximum sizes */
#define MAX_LINE 1024
#define MAX_TOKENS 8
#define MAX_SKU_LEN 64
#define MAX_ORDER_LEN 64

typedef struct {
    char sku[MAX_SKU_LEN];
    int total_stock;      /* Total units added (not reduced by reservations) */
    int reserved_units;   /* Units currently held by active reservations */
} SkuEntry;

typedef struct {
    char order_id[MAX_ORDER_LEN];
    char sku[MAX_SKU_LEN];
    int qty;
    int status;           /* 0 = reserved, 1 = shipped, 2 = cancelled */
} OrderEntry;

static SkuEntry *skus = NULL;
static size_t num_skus = 0;
static size_t cap_skus = 0;

static OrderEntry *orders = NULL;
static size_t num_orders = 0;
static size_t cap_orders = 0;

/* Find or create a SKU entry. Returns pointer to the entry. */
static SkuEntry *find_or_create_sku(const char *sku) {
    for (size_t i = 0; i < num_skus; i++) {
        if (strcmp(skus[i].sku, sku) == 0) {
            return &skus[i];
        }
    }
    /* Not found: create new */
    if (num_skus >= cap_skus) {
        cap_skus = cap_skus ? cap_skus * 2 : 16;
        skus = realloc(skus, cap_skus * sizeof(SkuEntry));
        if (!skus) {
            fprintf(stderr, "Out of memory\n");
            exit(1);
        }
    }
    SkuEntry *e = &skus[num_skus++];
    strncpy(e->sku, sku, MAX_SKU_LEN - 1);
    e->sku[MAX_SKU_LEN - 1] = '\0';
    e->total_stock = 0;
    e->reserved_units = 0;
    return e;
}

/* Find an existing SKU entry. Returns NULL if not found. */
static SkuEntry *find_sku(const char *sku) {
    for (size_t i = 0; i < num_skus; i++) {
        if (strcmp(skus[i].sku, sku) == 0) {
            return &skus[i];
        }
    }
    return NULL;
}

/* Find an order by ID. Returns pointer or NULL. */
static OrderEntry *find_order(const char *order_id) {
    for (size_t i = 0; i < num_orders; i++) {
        if (strcmp(orders[i].order_id, order_id) == 0) {
            return &orders[i];
        }
    }
    return NULL;
}

/* Create a new order entry. Assumes it doesn't exist. */
static OrderEntry *create_order(const char *order_id, const char *sku, int qty) {
    if (num_orders >= cap_orders) {
        cap_orders = cap_orders ? cap_orders * 2 : 16;
        orders = realloc(orders, cap_orders * sizeof(OrderEntry));
        if (!orders) {
            fprintf(stderr, "Out of memory\n");
            exit(1);
        }
    }
    OrderEntry *o = &orders[num_orders++];
    strncpy(o->order_id, order_id, MAX_ORDER_LEN - 1);
    o->order_id[MAX_ORDER_LEN - 1] = '\0';
    strncpy(o->sku, sku, MAX_SKU_LEN - 1);
    o->sku[MAX_SKU_LEN - 1] = '\0';
    o->qty = qty;
    o->status = 0; /* reserved */
    return o;
}

/* Validate quantity: positive integer, no leading zeros, no sign. */
static int validate_qty(const char *s, int *out) {
    if (!s || !*s) return 0;
    /* Must be all digits */
    for (const char *p = s; *p; p++) {
        if (!isdigit((unsigned char)*p)) return 0;
    }
    /* No leading zero unless single digit '0' is not allowed anyway since Q must be positive */
    if (*s == '0') return 0; /* positive integer, so 0 is invalid, and leading zeros like 05 are invalid */
    long val = strtol(s, NULL, 10);
    if (val <= 0 || val > INT_MAX) return 0;
    *out = (int)val;
    return 1;
}

/* Tokenize a line into tokens separated by spaces. Returns number of tokens. */
static int tokenize(char *line, char **tokens, int max_tokens) {
    int count = 0;
    char *saveptr = NULL;
    char *tok = strtok_r(line, " \t", &saveptr);
    while (tok && count < max_tokens) {
        tokens[count++] = tok;
        tok = strtok_r(NULL, " \t", &saveptr);
    }
    return count;
}

int main(void) {
    char line[MAX_LINE];
    
    while (fgets(line, sizeof(line), stdin)) {
        /* Remove trailing newline/carriage return */
        size_t len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }
        
        /* Skip blank lines */
        if (len == 0) continue;
        
        char *tokens[MAX_TOKENS];
        int ntok = tokenize(line, tokens, MAX_TOKENS);
        
        if (ntok == 0) continue; /* shouldn't happen after blank check, but safe */
        
        const char *cmd = tokens[0];
        
        if (strcmp(cmd, "ADD") == 0) {
            if (ntok != 3) {
                printf("ERR bad command\n");
                continue;
            }
            const char *sku = tokens[1];
            int qty;
            if (!validate_qty(tokens[2], &qty)) {
                printf("ERR qty\n");
                continue;
            }
            SkuEntry *e = find_or_create_sku(sku);
            e->total_stock += qty;
            printf("OK\n");
            
        } else if (strcmp(cmd, "RESERVE") == 0) {
            if (ntok != 4) {
                printf("ERR bad command\n");
                continue;
            }
            const char *order_id = tokens[1];
            const char *sku = tokens[2];
            int qty;
            
            /* Check order exists first */
            if (find_order(order_id)) {
                printf("ERR order exists\n");
                continue;
            }
            
            /* Check qty validity */
            if (!validate_qty(tokens[3], &qty)) {
                printf("ERR qty\n");
                continue;
            }
            
            /* Check sku exists */
            SkuEntry *e = find_sku(sku);
            if (!e) {
                printf("ERR unknown sku\n");
                continue;
            }
            
            /* Check availability */
            int available = e->total_stock - e->reserved_units;
            if (qty > available) {
                printf("ERR insufficient\n");
                continue;
            }
            
            /* Create reservation */
            create_order(order_id, sku, qty);
            e->reserved_units += qty;
            printf("OK\n");
            
        } else if (strcmp(cmd, "SHIP") == 0) {
            if (ntok != 2) {
                printf("ERR bad command\n");
                continue;
            }
            const char *order_id = tokens[1];
            OrderEntry *o = find_order(order_id);
            if (!o) {
                printf("ERR unknown order\n");
                continue;
            }
            if (o->status != 0) {
                printf("ERR not reserved\n");
                continue;
            }
            /* Ship: reduce total stock and reserved units */
            SkuEntry *e = find_sku(o->sku);
            if (e) {
                e->total_stock -= o->qty;
                e->reserved_units -= o->qty;
            }
            o->status = 1; /* shipped */
            printf("OK\n");
            
        } else if (strcmp(cmd, "CANCEL") == 0) {
            if (ntok != 2) {
                printf("ERR bad command\n");
                continue;
            }
            const char *order_id = tokens[1];
            OrderEntry *o = find_order(order_id);
            if (!o) {
                printf("ERR unknown order\n");
                continue;
            }
            if (o->status != 0) {
                printf("ERR not reserved\n");
                continue;
            }
            /* Cancel: release reservation only, total stock unchanged */
            SkuEntry *e = find_sku(o->sku);
            if (e) {
                e->reserved_units -= o->qty;
            }
            o->status = 2; /* cancelled */
            printf("OK\n");
            
        } else if (strcmp(cmd, "STOCK") == 0) {
            if (ntok != 2) {
                printf("ERR bad command\n");
                continue;
            }
            const char *sku = tokens[1];
            SkuEntry *e = find_sku(sku);
            if (!e) {
                printf("ERR unknown sku\n");
                continue;
            }
            int available = e->total_stock - e->reserved_units;
            int reserved = e->reserved_units;
            printf("%d %d\n", available, reserved);
            
        } else {
            printf("ERR bad command\n");
        }
    }
    
    free(skus);
    free(orders);
    return 0;
}
