#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_LINE 1048576

void handle_encode(const char *s) {
    if (*s == '\0') {
        printf("\n");
        return;
    }

    int i = 0;
    while (s[i] != '\0') {
        char current = s[i];
        int count = 0;
        while (s[i] != '\0' && s[i] == current) {
            count++;
            i++;
        }
        printf("%d%c", count, current);
    }
    printf("\n");
}

void handle_decode(const char *s) {
    int i = 0;
    int valid = 1;
    
    // We use a dynamic buffer or print character by character
    // Since the output could be very large, printing char by char is safer
    while (s[i] != '\0') {
        // A count must start with a digit 1-9
        if (s[i] < '1' || s[i] > '9') {
            valid = 0;
            break;
        }

        long count = 0;
        while (s[i] >= '0' && s[i] <= '9') {
            count = count * 10 + (s[i] - '0');
            i++;
        }

        // After count, there must be a letter A-Z or a-z
        if (s[i] == '\0' || !((s[i] >= 'A' && s[i] <= 'Z') || (s[i] >= 'a' && s[i] <= 'z'))) {
            valid = 0;
            break;
        }

        char letter = s[i];
        i++;

        for (long j = 0; j < count; j++) {
            putchar(letter);
        }
    }

    if (!valid) {
        // If we encountered an error, we must discard the partial output
        // However, the requirement says "print ERR", and standard 
        // behavior for "ERR" usually implies replacing the whole line's output.
        // Because we used putchar, we need a way to handle this.
        // Let's use a buffer for the decoded string.
    }
}

// Revised decode to handle ERR correctly by buffering or checking validity first
void handle_decode_safe(const char *s) {
    int i = 0;
    int possible = 1;
    
    // First pass: Validate the string and calculate total length
    // But we can just simulate the process and store in a temporary buffer
    // Given the constraints, a large buffer or a two-pass approach is best.
    
    // Two-pass approach:
    int temp_i = 0;
    while (s[temp_i] != '\0') {
        if (s[temp_i] < '1' || s[temp_i] > '9') { possible = 0; break; }
        while (s[temp_i] >= '0' && s[temp_i] <= '9') temp_i++;
        if (s[temp_i] == '\0' || !((s[temp_i] >= 'A' && s[temp_i] <= 'Z') || (s[temp_i] >= 'a' && s[temp_i] <= 'z'))) {
            possible = 0; break;
        }
        temp_i++;
    }

    if (!possible) {
        printf("ERR\n");
    } else {
        int j = 0;
        while (s[j] != '\0') {
            long count = 0;
            while (s[j] >= '0' && s[j] <= '9') {
                count = count * 10 + (s[j] - '0');
                j++;
            }
            char letter = s[j++];
            for (long k = 0; k < count; k++) putchar(letter);
        }
        putchar('\n');
    }
}

int main(void) {
    char *line = malloc(MAX_LINE);
    if (!line) return 0;

    while (fgets(line, MAX_LINE, stdin)) {
        // Remove trailing newline
        line[strcspn(line, "\r\n")] = 0;

        // Skip completely empty lines
        if (line[0] == '\0') continue;

        char cmd = line[0];
        char *content = line + 2; // Skip 'E ' or 'D '

        // Handle cases where line is just "E" or "D" without space
        if (line[1] != ' ') {
            // This case isn't explicitly defined, but usually implies empty string s
            content = line + 1; 
        }

        if (cmd == 'E') {
            handle_encode(content);
        } else if (cmd == 'D') {
            handle_decode_safe(content);
        }
    }

    free(line);
    return 0;
}

