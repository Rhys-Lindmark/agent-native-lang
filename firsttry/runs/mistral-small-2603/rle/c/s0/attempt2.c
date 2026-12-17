#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <limits.h>

static void encode(const char *s) {
    if (*s == '\0') {
        putchar('\n');
        return;
    }

    char current = s[0];
    size_t count = 1;

    for (size_t i = 1; s[i] != '\0'; ++i) {
        if (s[i] == current) {
            ++count;
        } else {
            printf("%zu%c", count, current);
            current = s[i];
            count = 1;
        }
    }
    printf("%zu%c\n", count, current);
}

static int decode(const char *s) {
    if (*s == '\0') {
        putchar('\n');
        return 1;
    }

    const char *p = s;
    while (*p != '\0') {
        // Parse count
        if (!isdigit((unsigned char)*p)) {
            return 0;
        }

        unsigned long count = 0;
        while (isdigit((unsigned char)*p)) {
            count = count * 10 + (*p - '0');
            if (count > (unsigned long)INT_MAX) {
                return 0;
            }
            ++p;
        }

        if (count == 0) {
            return 0;
        }

        // Must have at least one character after count
        if (*p == '\0') {
            return 0;
        }

        // Output the character count times
        for (unsigned long i = 0; i < count; ++i) {
            putchar(*p);
        }
        ++p;
    }
    putchar('\n');
    return 1;
}

int main(void) {
    char *line = NULL;
    size_t len = 0;
    ssize_t read;

    while ((read = getline(&line, &len, stdin)) != -1) {
        // Skip completely empty lines
        if (read == 1 && line[0] == '\n') {
            continue;
        }

        // Remove trailing newline
        if (line[read - 1] == '\n') {
            line[read - 1] = '\0';
            --read;
        }

        if (read < 3 || (line[1] != ' ')) {
            continue;
        }

        char cmd = line[0];
        const char *arg = line + 2;

        switch (cmd) {
            case 'E':
                encode(arg);
                break;
            case 'D': {
                if (!decode(arg)) {
                    printf("ERR\n");
                }
                break;
            }
            default:
                break;
        }
    }

    free(line);
    return 0;
}
