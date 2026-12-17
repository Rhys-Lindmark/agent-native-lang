#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <math.h>

typedef long long ll;

typedef struct {
    ll p;
    ll q;
} Fraction;

typedef struct {
    ll* data;
    size_t size;
    size_t capacity;
} IntArray;

IntArray* create_int_array() {
    IntArray* arr = malloc(sizeof(IntArray));
    if (!arr) return NULL;
    arr->data = NULL;
    arr->size = 0;
    arr->capacity = 0;
    return arr;
}

void free_int_array(IntArray* arr) {
    if (arr) {
        free(arr->data);
        free(arr);
    }
}

int push_int(IntArray* arr, ll value) {
    if (arr->size >= arr->capacity) {
        size_t new_capacity = arr->capacity == 0 ? 8 : arr->capacity * 2;
        ll* new_data = realloc(arr->data, new_capacity * sizeof(ll));
        if (!new_data) return -1;
        arr->data = new_data;
        arr->capacity = new_capacity;
    }
    arr->data[arr->size++] = value;
    return 0;
}

Fraction reduce_fraction(ll p, ll q) {
    if (q == 0) {
        p = 1;
        q = 0;
    } else {
        ll g = llabs(p);
        if (g != 0) {
            g = llabs(g);
            ll tmp;
            while ((tmp = g) != 0) {
                g = q % g;
                q = tmp;
            }
            p /= q;
            q /= tmp;
        }
        if (q < 0) {
            p = -p;
            q = -q;
        }
    }
    return (Fraction){p, q};
}

Fraction compute_mean(IntArray* arr) {
    if (arr->size == 0) return (Fraction){0, 1};

    ll sum_p = 0;
    for (size_t i = 0; i < arr->size; i++) {
        sum_p += arr->data[i];
    }

    ll g = llabs(sum_p);
    ll q = arr->size;

    if (g != 0) {
        ll tmp;
        while ((tmp = g) != 0) {
            g = q % g;
            q = tmp;
        }
        sum_p /= q;
        q /= tmp;
    }

    return (Fraction){sum_p, q};
}

int compare_ll(const void* a, const void* b) {
    ll x = *(const ll*)a;
    ll y = *(const ll*)b;
    return (x > y) - (x < y);
}

int main() {
    IntArray* arr = create_int_array();
    if (!arr) {
        fprintf(stderr, "Memory allocation failed\n");
        return 0;
    }

    char* line = NULL;
    size_t len = 0;
    ssize_t read;
    int line_num = 0;

    while ((read = getline(&line, &len, stdin)) != -1) {
        line_num++;

        // Remove trailing newline if present
        if (read > 0 && line[read - 1] == '\n') {
            line[read - 1] = '\0';
            read--;
        }

        // Skip empty lines
        if (read == 0) continue;

        // Check for valid number format
        char* p = line;
        int is_negative = 0;

        if (*p == '-') {
            is_negative = 1;
            p++;
        } else if (*p == '+') {
            // Invalid format (task says no '+')
            printf("ERR %d\n", line_num);
            free_int_array(arr);
            free(line);
            return 0;
        }

        // Check if there are any digits
        if (*p == '\0') {
            printf("ERR %d\n", line_num);
            free_int_array(arr);
            free(line);
            return 0;
        }

        // Check all remaining characters are digits
        while (*p != '\0') {
            if (*p < '0' || *p > '9') {
                printf("ERR %d\n", line_num);
                free_int_array(arr);
                free(line);
                return 0;
            }
            p++;
        }

        // Convert to number
        errno = 0;
        char* endptr;
        long long num = strtoll(line, &endptr, 10);
        if (errno != 0 || *endptr != '\0') {
            printf("ERR %d\n", line_num);
            free_int_array(arr);
            free(line);
            return 0;
        }

        // Check range
        if (num < -1000000000 || num > 1000000000) {
            printf("ERR %d\n", line_num);
            free_int_array(arr);
            free(line);
            return 0;
        }

        // Store the number
        if (push_int(arr, num) != 0) {
            fprintf(stderr, "Memory allocation failed\n");
            free_int_array(arr);
            free(line);
            return 0;
        }
    }

    free(line);

    // Handle case where last line had no newline
    if (line_num == 0 || (read == -1 && errno != 0 && !feof(stdin))) {
        // This shouldn't happen with valid input per problem statement
        printf("ERR %d\n", line_num + 1);
        free_int_array(arr);
        return 0;
    }

    if (arr->size == 0) {
        printf("EMPTY\n");
        free_int_array(arr);
        return 0;
    }

    // Compute statistics
    qsort(arr->data, arr->size, sizeof(ll), compare_ll);

    ll sum = 0;
    for (size_t i = 0; i < arr->size; i++) {
        sum += arr->data[i];
    }

    ll min = arr->data[0];
    ll max = arr->data[arr->size - 1];
    ll median = arr->data[(arr->size - 1) / 2];

    Fraction mean = compute_mean(arr);

    // Print results
    printf("sum %lld\n", sum);
    printf("min %lld max %lld\n", min, max);
    printf("median %lld\n", median);
    printf("mean %lld/%lld\n", mean.p, mean.q);

    free_int_array(arr);
    return 0;
}
