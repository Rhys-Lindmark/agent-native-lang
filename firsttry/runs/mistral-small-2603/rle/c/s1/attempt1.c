#include <stdio.h>
#include <ctype.h>
#include <string.h>
#include <stdlib.h>

void encode(const char *s) {
    if (s[0] == '\0') {
        putchar('\n');
        return;
    }

    char current = s[0];
    int count = 1;

    for (int i = 1; s[i] != '\0'; i++) {
        if (s[i] == current) {
            count++;
        } else {
            printf("%d%c", count, current);
            current = s[i];
            count = 1;
        }
    }
    printf("%d%c\n", count, current);
}

int decode(const char *s) {
    if (s[0] == '\0') {
        printf("\n");
        return 1;
    }

    int pos = 0;
    while (s[pos] != '\0') {
        // Parse number
        if (!isdigit(s[pos])) {
            return 0;
        }

        int num = 0;
        while (isdigit(s[pos])) {
            num = num * 10 + (s[pos] - '0');
            if (num > 1000000) { // Prevent overflow and unreasonable numbers
                return 0;
            }
            pos++;
        }

        if (num == 0) {
            return 0;
        }

        // Check for letter
        if (s[pos] == '\0') {
            return 0;
        }
        if (!isalpha(s[pos])) {
            return 0;
        }

        // Print the character 'num' times
        for (int i = 0; i < num; i++) {
            putchar(s[pos]);
        }

        pos++;
    }
    putchar('\n');
    return 1;
}

int main() {
    char *line = NULL;
    size_t len = 0;
    ssize_t read;

    while ((read = getline(&line, &len, stdin)) != -1) {
        // Skip empty lines
        if (read <= 1) {
            continue;
        }

        // Remove newline
        if (line[read - 1] == '\n') {
            line[read - 1] = '\0';
            read--;
        }

        if (read < 2 || line[1] != ' ' || (line[0] != 'E' && line[0] != 'D')) {
            continue;
        }

        const char *content = line + 2;

        if (line[0] == 'E') {
            encode(content);
        } else if (line[0] == 'D') {
            if (!decode(content)) {
                printf("ERR\n");
            }
        }
    }

    free(line);
    return 0;
}
