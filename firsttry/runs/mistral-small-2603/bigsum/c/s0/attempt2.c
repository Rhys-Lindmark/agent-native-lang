#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <gmp.h>

static void print_mpz(const mpz_t n) {
    char *s = mpz_get_str(NULL, 10, n);
    puts(s);
    free(s);
}

int main(void) {
    mpz_t total, prefix, current, max_prefix;
    mpz_inits(total, prefix, current, max_prefix, NULL);
    mpz_set_ui(total, 0);
    mpz_set_ui(prefix, 0);
    mpz_set_ui(max_prefix, 0);

    char *line = NULL;
    size_t len = 0;
    ssize_t nread;

    while ((nread = getline(&line, &len, stdin)) != -1) {
        if (nread == 1 && line[0] == '\n') continue; // blank line
        if (line[nread - 1] == '\n') line[nread - 1] = '\0';

        char *endptr = NULL;
        errno = 0;
        long long x = strtoll(line, &endptr, 10);
        if (errno == ERANGE || *endptr != '\0') {
            // Handle arbitrary integers with GMP
            mpz_set_str(current, line, 10);
        } else {
            mpz_set_si(current, x);
        }

        mpz_add(total, total, current);
        mpz_add(prefix, prefix, current);
        if (mpz_cmp(prefix, max_prefix) > 0) {
            mpz_set(max_prefix, prefix);
        }
    }

    free(line);
    print_mpz(total);
    print_mpz(max_prefix);
    mpz_clears(total, prefix, current, max_prefix, NULL);
    return 0;
}
