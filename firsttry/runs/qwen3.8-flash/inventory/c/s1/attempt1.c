#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

/* ---------- Hash table for SKUs (key: string, value: struct SKU) ---------- */

typedef struct {
    char *sku;          /* owned copy of the key */
    int total_stock;    /* total units added via ADD */
    int reserved;       /* units currently held by active reservations */
} SKU;

typedef struct {
    SKU *entry;         /* NULL if empty, non-NULL if occupied */
    int used;           /* 1 if this slot was ever used (for deletion logic, but we never delete) */
} HashBucket;

static HashBucket *g_sku_table = NULL;
static size_t g_sku_capacity = 0;
static size_t g_sku_count = 0;

static unsigned long hash_str(const char *s) {
    unsigned long h = 5381;
    while (*s) {
        h = ((h << 5) + h) + (unsigned char)*s;
        s++;
    }
    return h;
}

static void sku_table_init(size_t cap) {
    g_sku_capacity = cap;
    g_sku_table = calloc(cap, sizeof(HashBucket));
    if (!g_sku_table) {
        fprintf(stderr, "out of memory\n");
        exit(1);
    }
}

static void sku_table_resize(void) {
    size_t old_cap = g_sku_capacity;
    HashBucket *old_table = g_sku_table;
    size_t new_cap = old_cap * 2;
    g_sku_table = calloc(new_cap, sizeof(HashBucket));
    if (!g_sku_table) {
        fprintf(stderr, "out of memory\n");
        exit(1);
    }
    g_sku_capacity = new_cap;
    for (size_t i = 0; i < old_cap; i++) {
        if (old_table[i].used && old_table[i].entry) {
            unsigned long h = hash_str(old_table[i].entry->sku) % new_cap;
            while (g_sku_table[h].used) {
                h = (h + 1) % new_cap;
            }
            g_sku_table[h].entry = old_table[i].entry;
            g_sku_table[h].used = 1;
        }
    }
    free(old_table);
}

static SKU *sku_find(const char *key) {
    if (g_sku_capacity == 0) return NULL;
    unsigned long h = hash_str(key) % g_sku_capacity;
    for (size_t i = 0; i < g_sku_capacity; i++) {
        size_t idx = (h + i) % g_sku_capacity;
        if (!g_sku_table[idx].used) return NULL;
        if (strcmp(g_sku_table[idx].entry->sku, key) == 0) {
            return g_sku_table[idx].entry;
        }
    }
    return NULL;
}

static SKU *sku_insert_or_get(const char *key) {
    if (g_sku_capacity == 0 || g_sku_count * 4 >= g_sku_capacity * 3) {
        sku_table_resize();
    }
    unsigned long h = hash_str(key) % g_sku_capacity;
    for (size_t i = 0; i < g_sku_capacity; i++) {
        size_t idx = (h + i) % g_sku_capacity;
        if (!g_sku_table[idx].used) {
            SKU *s = malloc(sizeof(SKU));
            if (!s) { fprintf(stderr, "out of memory\n"); exit(1); }
            s->sku = strdup(key);
            if (!s->sku) { fprintf(stderr, "out of memory\n"); exit(1); }
            s->total_stock = 0;
            s->reserved = 0;
            g_sku_table[idx].entry = s;
            g_sku_table[idx].used = 1;
            g_sku_count++;
            return s;
        }
        if (strcmp(g_sku_table[idx].entry->sku, key) == 0) {
            return g_sku_table[idx].entry;
        }
    }
    return NULL; /* should not happen */
}

/* ---------- Hash table for Orders (key: order id, value: struct Order) ---------- */

typedef enum {
    ORDER_RESERVED,
    ORDER_SHIPPED,
    ORDER_CANCELLED
} OrderStatus;

typedef struct {
    char *order_id;     /* owned copy */
    SKU *sku;           /* pointer to SKU (not owned) */
    int qty;
    OrderStatus status;
} Order;

typedef struct {
    Order *entry;
    int used;
} OrderBucket;

static OrderBucket *g_order_table = NULL;
static size_t g_order_capacity = 0;
static size_t g_order_count = 0;

static void order_table_init(size_t cap) {
    g_order_capacity = cap;
    g_order_table = calloc(cap, sizeof(OrderBucket));
    if (!g_order_table) {
        fprintf(stderr, "out of memory\n");
        exit(1);
    }
}

static void order_table_resize(void) {
    size_t old_cap = g_order_capacity;
    OrderBucket *old_table = g_order_table;
    size_t new_cap = old_cap * 2;
    g_order_table = calloc(new_cap, sizeof(OrderBucket));
    if (!g_order_table) {
        fprintf(stderr, "out of memory\n");
        exit(1);
    }
    g_order_capacity = new_cap;
    for (size_t i = 0; i < old_cap; i++) {
        if (old_table[i].used && old_table[i].entry) {
            unsigned long h = hash_str(old_table[i].entry->order_id) % new_cap;
            while (g_order_table[h].used) {
                h = (h + 1) % new_cap;
            }
            g_order_table[h].entry = old_table[i].entry;
            g_order_table[h].used = 1;
        }
    }
    free(old_table);
}

static Order *order_find(const char *key) {
    if (g_order_capacity == 0) return NULL;
    unsigned long h = hash_str(key) % g_order_capacity;
    for (size_t i = 0; i < g_order_capacity; i++) {
        size_t idx = (h + i) % g_order_capacity;
        if (!g_order_table[idx].used) return NULL;
        if (strcmp(g_order_table[idx].entry->order_id, key) == 0) {
            return g_order_table[idx].entry;
        }
    }
    return NULL;
}

static Order *order_insert(const char *key, SKU *sku, int qty) {
    if (g_order_capacity == 0 || g_order_count * 4 >= g_order_capacity * 3) {
        order_table_resize();
    }
    unsigned long h = hash_str(key) % g_order_capacity;
    for (size_t i = 0; i < g_order_capacity; i++) {
        size_t idx = (h + i) % g_order_capacity;
        if (!g_order_table[idx].used) {
            Order *o = malloc(sizeof(Order));
            if (!o) { fprintf(stderr, "out of memory\n"); exit(1); }
            o->order_id = strdup(key);
            if (!o->order_id) { fprintf(stderr, "out of memory\n"); exit(1); }
            o->sku = sku;
            o->qty = qty;
            o->status = ORDER_RESERVED;
            g_order_table[idx].entry = o;
            g_order_table[idx].used = 1;
            g_order_count++;
            return o;
        }
        /* If key exists, caller should have checked first. But just in case: */
        if (strcmp(g_order_table[idx].entry->order_id, key) == 0) {
            return g_order_table[idx].entry;
        }
    }
    return NULL;
}

/* ---------- Validation helpers ---------- */

static int is_valid_qty(const char *s) {
    if (!s || *s == '\0') return 0;
    /* Must be all digits */
    for (const char *p = s; *p; p++) {
        if (!isdigit((unsigned char)*p)) return 0;
    }
    /* No leading zero unless it's a single digit? Wait: "positive integer written without a leading zero" */
    /* So "0" is invalid because it's not positive. "05" invalid. "5" valid. */
    /* Actually "0" fails positivity check too, but let's ensure no leading zeros: */
    if (s[0] == '0') return 0;
    /* It must represent a positive integer, so at least one digit and > 0 */
    /* Since no leading zeros and all digits, if length >= 1 and first char != '0', it's >= 1 */
    return 1;
}

/* Parse tokens from a line. Returns number of tokens, fills array up to max_tokens. */
static int parse_line(char *line, const char **tokens, int max_tokens) {
    int count = 0;
    char *p = line;
    /* Skip leading whitespace */
    while (*p && isspace((unsigned char)*p)) p++;
    while (*p && count < max_tokens) {
        tokens[count++] = p;
        /* Advance to end of token */
        while (*p && !isspace((unsigned char)*p)) p++;
        if (*p) {
            *p = '\0';
            p++;
            /* Skip more whitespace */
            while (*p && isspace((unsigned char)*p)) p++;
        }
    }
    return count;
}

int main(void) {
    sku_table_init(64);
    order_table_init(64);

    char *line = NULL;
    size_t len = 0;
    ssize_t nread;

    while ((nread = getline(&line, &len, stdin)) != -1) {
        /* Remove trailing newline/carriage return */
        while (nread > 0 && (line[nread-1] == '\n' || line[nread-1] == '\r')) {
            line[--nread] = '\0';
        }

        /* Check for blank line */
        int all_space = 1;
        for (int i = 0; i < nread; i++) {
            if (!isspace((unsigned char)line[i])) {
                all_space = 0;
                break;
            }
        }
        if (all_space) continue;

        const char *tokens[16];
        int nt = parse_line(line, tokens, 16);

        if (nt == 0) continue;

        const char *cmd = tokens[0];

        if (strcmp(cmd, "ADD") == 0) {
            if (nt != 3) {
                printf("ERR bad command\n");
                continue;
            }
            const char *sku_name = tokens[1];
            const char *qty_str = tokens[2];
            if (!is_valid_qty(qty_str)) {
                printf("ERR qty\n");
                continue;
            }
            int qty = atoi(qty_str);
            SKU *s = sku_insert_or_get(sku_name);
            s->total_stock += qty;
            printf("OK\n");
        } else if (strcmp(cmd, "RESERVE") == 0) {
            if (nt != 4) {
                printf("ERR bad command\n");
                continue;
            }
            const char *order_id = tokens[1];
            const char *sku_name = tokens[2];
            const char *qty_str = tokens[3];

            /* Check order exists first */
            Order *existing = order_find(order_id);
            if (existing) {
                printf("ERR order exists\n");
                continue;
            }

            /* Then check qty */
            if (!is_valid_qty(qty_str)) {
                printf("ERR qty\n");
                continue;
            }
            int qty = atoi(qty_str);

            /* Then check unknown sku */
            SKU *s = sku_find(sku_name);
            if (!s) {
                printf("ERR unknown sku\n");
                continue;
            }

            /* Then check insufficient */
            int available = s->total_stock - s->reserved;
            if (qty > available) {
                printf("ERR insufficient\n");
                continue;
            }

            /* Success */
            s->reserved += qty;
            order_insert(order_id, s, qty);
            printf("OK\n");
        } else if (strcmp(cmd, "SHIP") == 0) {
            if (nt != 2) {
                printf("ERR bad command\n");
                continue;
            }
            const char *order_id = tokens[1];
            Order *o = order_find(order_id);
            if (!o) {
                printf("ERR unknown order\n");
                continue;
            }
            if (o->status != ORDER_RESERVED) {
                printf("ERR not reserved\n");
                continue;
            }
            /* Ship: units leave stock */
            o->sku->total_stock -= o->qty;
            o->sku->reserved -= o->qty;
            o->status = ORDER_SHIPPED;
            printf("OK\n");
        } else if (strcmp(cmd, "CANCEL") == 0) {
            if (nt != 2) {
                printf("ERR bad command\n");
                continue;
            }
            const char *order_id = tokens[1];
            Order *o = order_find(order_id);
            if (!o) {
                printf("ERR unknown order\n");
                continue;
            }
            if (o->status != ORDER_RESERVED) {
                printf("ERR not reserved\n");
                continue;
            }
            /* Cancel: units become available again */
            o->sku->reserved -= o->qty;
            o->status = ORDER_CANCELLED;
            printf("OK\n");
        } else if (strcmp(cmd, "STOCK") == 0) {
            if (nt != 2) {
                printf("ERR bad command\n");
                continue;
            }
            const char *sku_name = tokens[1];
            SKU *s = sku_find(sku_name);
            if (!s) {
                printf("ERR unknown sku\n");
                continue;
            }
            int available = s->total_stock - s->reserved;
            int reserved = s->reserved;
            printf("%d %d\n", available, reserved);
        } else {
            printf("ERR bad command\n");
        }
    }

    free(line);
    return 0;
}
