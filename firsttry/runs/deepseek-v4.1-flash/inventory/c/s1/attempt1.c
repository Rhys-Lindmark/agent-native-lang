#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_LINE 4096

typedef struct Sku {
    char *name;
    long long stock;
    long long reserved;
    struct Sku *next;
} Sku;

typedef struct Order {
    char *id;
    char *sku_name;
    long long qty;
    int state; /* 0 = reserved, 1 = shipped, 2 = cancelled */
    struct Order *next;
} Order;

static Sku *skus = NULL;
static Order *orders = NULL;

static Sku *find_sku(const char *name) {
    for (Sku *s = skus; s; s = s->next)
        if (strcmp(s->name, name) == 0) return s;
    return NULL;
}

static Sku *get_or_create_sku(const char *name) {
    Sku *s = find_sku(name);
    if (s) return s;
    s = malloc(sizeof(Sku));
    s->name = strdup(name);
    s->stock = 0;
    s->reserved = 0;
    s->next = skus;
    skus = s;
    return s;
}

static Order *find_order(const char *id) {
    for (Order *o = orders; o; o = o->next)
        if (strcmp(o->id, id) == 0) return o;
    return NULL;
}

static int valid_qty(const char *s) {
    if (!s || !*s) return 0;
    if (s[0] == '0') return 0;
    if (!isdigit((unsigned char)s[0])) return 0;
    for (const char *p = s; *p; p++)
        if (!isdigit((unsigned char)*p)) return 0;
    /* check overflow loosely: length */
    if (strlen(s) > 18) return 0;
    return 1;
}

static long long parse_qty(const char *s) {
    return strtoll(s, NULL, 10);
}

int main(void) {
    char line[MAX_LINE];
    while (fgets(line, sizeof line, stdin)) {
        /* strip newline */
        size_t len = strlen(line);
        while (len && (line[len-1] == '\n' || line[len-1] == '\r'))
            line[--len] = '\0';

        /* tokenize */
        char *tokens[8];
        int nt = 0;
        char *p = line;
        while (*p) {
            while (*p == ' ' || *p == '\t') p++;
            if (!*p) break;
            if (nt >= 8) { nt = -1; break; }
            tokens[nt++] = p;
            while (*p && *p != ' ' && *p != '\t') p++;
            if (*p) { *p = '\0'; p++; }
        }
        if (nt == 0) continue; /* blank line */

        if (nt < 0) {
            printf("ERR bad command\n");
            continue;
        }

        const char *cmd = tokens[0];

        if (strcmp(cmd, "ADD") == 0) {
            if (nt != 3) { printf("ERR bad command\n"); continue; }
            if (!valid_qty(tokens[2])) { printf("ERR qty\n"); continue; }
            Sku *s = get_or_create_sku(tokens[1]);
            s->stock += parse_qty(tokens[2]);
            printf("OK\n");
        } else if (strcmp(cmd, "RESERVE") == 0) {
            if (nt != 4) { printf("ERR bad command\n"); continue; }
            if (find_order(tokens[1])) { printf("ERR order exists\n"); continue; }
            if (!valid_qty(tokens[3])) { printf("ERR qty\n"); continue; }
            Sku *s = find_sku(tokens[2]);
            if (!s) { printf("ERR unknown sku\n"); continue; }
            long long q = parse_qty(tokens[3]);
            long long avail = s->stock - s->reserved;
            if (q > avail) { printf("ERR insufficient\n"); continue; }
            s->reserved += q;
            Order *o = malloc(sizeof(Order));
            o->id = strdup(tokens[1]);
            o->sku_name = strdup(tokens[2]);
            o->qty = q;
            o->state = 0;
            o->next = orders;
            orders = o;
            printf("OK\n");
        } else if (strcmp(cmd, "SHIP") == 0) {
            if (nt != 2) { printf("ERR bad command\n"); continue; }
            Order *o = find_order(tokens[1]);
            if (!o) { printf("ERR unknown order\n"); continue; }
            if (o->state != 0) { printf("ERR not reserved\n"); continue; }
            Sku *s = find_sku(o->sku_name);
            s->stock -= o->qty;
            s->reserved -= o->qty;
            o->state = 1;
            printf("OK\n");
        } else if (strcmp(cmd, "CANCEL") == 0) {
            if (nt != 2) { printf("ERR bad command\n"); continue; }
            Order *o = find_order(tokens[1]);
            if (!o) { printf("ERR unknown order\n"); continue; }
            if (o->state != 0) { printf("ERR not reserved\n"); continue; }
            Sku *s = find_sku(o->sku_name);
            s->reserved -= o->qty;
            o->state = 2;
            printf("OK\n");
        } else if (strcmp(cmd, "STOCK") == 0) {
            if (nt != 2) { printf("ERR bad command\n"); continue; }
            Sku *s = find_sku(tokens[1]);
            if (!s) { printf("ERR unknown sku\n"); continue; }
            printf("%lld %lld\n", s->stock - s->reserved, s->reserved);
        } else {
            printf("ERR bad command\n");
        }
    }
    return 0;
}
