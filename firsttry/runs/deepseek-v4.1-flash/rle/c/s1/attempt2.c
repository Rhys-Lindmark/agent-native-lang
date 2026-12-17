#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdint.h>

static int is_letter(int c) {
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t nread;

    while ((nread = getline(&line, &cap, stdin)) != -1) {
        /* Strip trailing newline (and possible \r) */
        while (nread > 0 && (line[nread-1] == '\n' || line[nread-1] == '\r')) {
            line[--nread] = '\0';
        }
        if (nread == 0) continue; /* skip empty lines */

        /* Expect "E " or "D " */
        if (nread < 2 || (line[0] != 'E' && line[0] != 'D') || line[1] != ' ') {
            continue;
        }

        char cmd = line[0];
        const char *s = line + 2;

        if (cmd == 'E') {
            /* Encode */
            const char *p = s;
            while (*p) {
                char c = *p;
                long count = 0;
                while (*p == c) { count++; p++; }
                printf("%ld%c", count, c);
            }
            putchar('\n');
        } else {
            /* Decode */
            int valid = 1;
            const char *p = s;
            size_t outcap = 64, outlen = 0;
            char *out = malloc(outcap);
            if (!out) return 0;

            while (*p && valid) {
                if (!isdigit((unsigned char)*p)) { valid = 0; break; }
                if (*p == '0') { valid = 0; break; }
                long count = 0;
                while (isdigit((unsigned char)*p)) {
                    count = count * 10 + (*p - '0');
                    if (count > 100000000L) { valid = 0; break; }
                    p++;
                }
                if (!valid) break;
                if (!is_letter((unsigned char)*p)) { valid = 0; break; }
                char c = *p++;
                if (outlen + (size_t)count + 1 > outcap) {
                    size_t need = outlen + (size_t)count + 1;
                    size_t newcap = outcap;
                    while (newcap < need) {
                        if (newcap > SIZE_MAX/2) { newcap = need; break; }
                        newcap *= 2;
                    }
                    char *tmp = realloc(out, newcap);
                    if (!tmp) { free(out); return 0; }
                    out = tmp;
                    outcap = newcap;
                }
                memset(out + outlen, c, (size_t)count);
                outlen += (size_t)count;
            }

            if (valid) {
                out[outlen] = '\0';
                fwrite(out, 1, outlen, stdout);
                putchar('\n');
            } else {
                printf("ERR\n");
            }
            free(out);
        }
    }

    free(line);
    return 0;
}
