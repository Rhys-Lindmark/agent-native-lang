#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

static int is_letter(int c) {
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t len;

    while ((len = getline(&line, &cap, stdin)) != -1) {
        /* Strip trailing newline (and possible \r) */
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }
        if (len == 0) continue;

        char cmd = line[0];
        if (len < 2 || line[1] != ' ') {
            /* Malformed command line; only E/D forms expected */
            if (cmd == 'E' || cmd == 'D') {
                /* E with no space -> treat as empty? Task says format is "E <s>".
                   We'll be lenient: if len==1, s is empty. */
            }
            if (len == 1 && (cmd == 'E' || cmd == 'D')) {
                /* empty string */
                if (cmd == 'E') {
                    putchar('\n');
                } else {
                    /* D with empty s: valid (zero pairs) -> empty line */
                    putchar('\n');
                }
                continue;
            }
            /* Unknown command: ignore? Task doesn't specify; skip */
            continue;
        }

        char *s = line + 2;
        size_t slen = len - 2;

        if (cmd == 'E') {
            /* Validate: only letters */
            int ok = 1;
            for (size_t i = 0; i < slen; i++) {
                if (!is_letter((unsigned char)s[i])) { ok = 0; break; }
            }
            if (!ok) {
                /* Not specified; but E expects only letters. Print nothing? 
                   We'll just skip invalid lines silently. */
                continue;
            }
            size_t i = 0;
            while (i < slen) {
                char c = s[i];
                size_t j = i;
                while (j < slen && s[j] == c) j++;
                size_t cnt = j - i;
                printf("%zu%c", cnt, c);
                i = j;
            }
            putchar('\n');
        } else if (cmd == 'D') {
            /* Decode */
            size_t i = 0;
            int valid = 1;
            /* We'll build output into a dynamic buffer */
            size_t outcap = slen * 4 + 16;
            char *out = malloc(outcap);
            size_t outlen = 0;
            if (!out) { valid = 0; }

            while (valid && i < slen) {
                if (!isdigit((unsigned char)s[i])) { valid = 0; break; }
                /* No leading zeros */
                if (s[i] == '0') { valid = 0; break; }
                size_t num = 0;
                size_t start = i;
                while (i < slen && isdigit((unsigned char)s[i])) {
                    num = num * 10 + (size_t)(s[i] - '0');
                    if (num > 1000000000) { valid = 0; break; }
                    i++;
                }
                if (!valid) break;
                if (i >= slen || !is_letter((unsigned char)s[i])) { valid = 0; break; }
                char c = s[i];
                i++;
                /* Append num copies */
                if (outlen + num + 1 > outcap) {
                    size_t newcap = (outlen + num + 1) * 2;
                    char *tmp = realloc(out, newcap);
                    if (!tmp) { valid = 0; break; }
                    out = tmp;
                    outcap = newcap;
                }
                memset(out + outlen, c, num);
                outlen += num;
                (void)start;
            }

            if (valid) {
                fwrite(out, 1, outlen, stdout);
                putchar('\n');
            } else {
                printf("ERR\n");
            }
            free(out);
        } else {
            /* Unknown command: skip */
        }
    }

    free(line);
    return 0;
}
