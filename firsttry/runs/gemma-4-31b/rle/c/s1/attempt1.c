#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_LINE 65536

void handle_encode(const char *s) {
    if (*s == '\0') {
        printf("\n");
        return;
    }

    const char *p = s;
    while (*p) {
        char current = *p;
        int count = 0;
        while (*p == current) {
            count++;
            p++;
        }
        printf("%d%c", count, current);
    }
    printf("\n");
}

void handle_decode(const char *s) {
    const char *p = s;
    
    // Empty string is valid encoding (decodes to empty line)
    if (*p == '\0') {
        printf("\n");
        return;
    }

    while (*p) {
        // Count must start with a digit
        if (!isdigit((unsigned char)*p)) {
            printf("ERR\n");
            return;
        }

        // No leading zeros allowed unless the number is just '0', 
        // but task says count >= 1, so '0' is always invalid.
        if (*p == '0') {
            printf("ERR\n");
            return;
        }

        long long count = 0;
        while (isdigit((unsigned char)*p)) {
            count = count * 10 + (*p - '0');
            p++;
        }

        // After the number, there must be a letter
        if (!(*p >= 'A' && *p <= 'Z') && !(*p >= 'a' && *p <= 'z')) {
            printf("ERR\n");
            return;
        }

        char letter = *p;
        p++;

        for (long long i = 0; i < count; i++) {
            putchar(letter);
        }
    }
    printf("\n");
}

int main(void) {
    char line[MAX_LINE];
    while (fgets(line, sizeof(line), stdin)) {
        // Remove trailing newline
        size_t len = strlen(line);
        if (len > 0 && line[len - 1] == '\n') {
            line[len - 1] = '\0';
            len--;
        }

        // Skip completely empty lines
        if (len == 0) continue;

        // Command is first char, then space, then string
        if (line[0] == 'E' && (len == 1 || line[1] == ' ')) {
            const char *s = (len > 2) ? &line[2] : "";
            handle_encode(s);
        } else if (line[0] == 'D' && (len == 1 || line[1] == ' ')) {
            const char *s = (len > 2) ? &line[2] : "";
            handle_decode(s);
        } else {
            // This handles cases that don't match "E " or "D " 
            // though task implies valid command starts.
            // If it's just a random char, we ignore or treat as invalid.
            // Based on task, we only process E and D.
        }
    }
    return 0;
}

