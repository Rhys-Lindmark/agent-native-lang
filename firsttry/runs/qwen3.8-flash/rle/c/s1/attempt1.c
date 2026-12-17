#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <stdlib.h>

int main(void) {
    char line[1024];
    
    while (fgets(line, sizeof(line), stdin)) {
        // Remove trailing newline if present
        size_t len = strlen(line);
        if (len > 0 && line[len - 1] == '\n') {
            line[len - 1] = '\0';
            len--;
        }
        
        // Skip completely empty lines
        if (len == 0) {
            continue;
        }
        
        // Check for command format: "E ..." or "D ..."
        if (len < 2 || line[1] != ' ') {
            // Invalid format? The problem says each input line is `E <s>` or `D <s>`.
            // If it doesn't match, we might need to handle it. But let's assume valid input format.
            // Actually, the spec says "Each input line is E <s> or D <s>". So we can assume that structure.
            // But what if the line is just "E" with no space? That would be len=1, which fails the check above.
            // Let's re-read: "a command letter, one space, then the rest of the line (which may be empty)."
            // So minimum length is 2: e.g., "E " where s is empty.
            // If len < 2, it's not a valid command line as per spec. But the problem doesn't specify what to do.
            // Let's assume all inputs are well-formed as described.
            continue;
        }
        
        char cmd = line[0];
        const char *s = line + 2; // skip "X "
        
        if (cmd == 'E') {
            // Encode
            size_t slen = strlen(s);
            if (slen == 0) {
                printf("\n");
            } else {
                size_t i = 0;
                while (i < slen) {
                    char current = s[i];
                    size_t count = 1;
                    while (i + count < slen && s[i + count] == current) {
                        count++;
                    }
                    printf("%zu%c", count, current);
                    i += count;
                }
                printf("\n");
            }
        } else if (cmd == 'D') {
            // Decode
            size_t slen = strlen(s);
            int valid = 1;
            size_t pos = 0;
            
            if (slen == 0) {
                // Empty string decodes to empty string
                printf("\n");
                continue;
            }
            
            while (pos < slen) {
                // Parse count: decimal integer >= 1 with no leading zeros
                if (!isdigit((unsigned char)s[pos])) {
                    valid = 0;
                    break;
                }
                
                // Check for leading zero: if first digit is '0', invalid
                if (s[pos] == '0') {
                    valid = 0;
                    break;
                }
                
                // Read the full number
                size_t num_start = pos;
                unsigned long long count = 0;
                while (pos < slen && isdigit((unsigned char)s[pos])) {
                    count = count * 10 + (s[pos] - '0');
                    pos++;
                }
                
                // After digits, must have a letter
                if (pos >= slen) {
                    valid = 0;
                    break;
                }
                
                if (!isalpha((unsigned char)s[pos])) {
                    valid = 0;
                    break;
                }
                
                char letter = s[pos];
                pos++;
                
                // Output the letter 'count' times
                for (unsigned long long k = 0; k < count; k++) {
                    putchar(letter);
                }
            }
            
            if (valid) {
                printf("\n");
            } else {
                printf("ERR\n");
            }
        } else {
            // Unknown command - shouldn't happen per spec
            printf("ERR\n");
        }
    }
    
    return 0;
}
