#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

static int is_letter(unsigned char c) {
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
}

static void encode(const char *s, size_t len) {
    if (len == 0) {
        printf("\n");
        return;
    }
    size_t i = 0;
    while (i < len) {
        char ch = s[i];
        size_t j = i + 1;
        while (j < len && s[j] == ch) {
            j++;
        }
        size_t count = j - i;
        printf("%zu%c", count, ch);
        i = j;
    }
    printf("\n");
}

static int decode(const char *s, size_t len) {
    if (len == 0) {
        /* Empty string is a valid encoding of an empty string */
        printf("\n");
        return 0;
    }
    
    size_t i = 0;
    while (i < len) {
        /* Parse count: must be digits, no leading zeros unless single digit 0? 
           But spec says count >= 1 and no leading zeros. So first digit cannot be '0'. */
        if (!isdigit((unsigned char)s[i])) {
            return -1;
        }
        
        /* Check for leading zero */
        if (s[i] == '0') {
            return -1;
        }
        
        /* Parse the number */
        unsigned long long num = 0;
        size_t start_num = i;
        while (i < len && isdigit((unsigned char)s[i])) {
            if (num > (ULLONG_MAX / 10)) {
                /* Overflow check - though practically counts won't exceed memory limits easily,
                   but we should handle gracefully or assume reasonable input.
                   For safety, let's cap or error on absurdly large numbers that would cause overflow.
                   Since we're printing characters, extremely large counts are problematic.
                   Let's just use strtoull-like logic but careful with bounds.
                   Actually, let's parse into unsigned long long and check against reasonable limit.
                   If count is too large to allocate/print, it's effectively invalid in practice,
                   but spec doesn't say max length. We'll try to print as many as possible?
                   No, better to treat huge numbers as potential issues.
                   Let's just accumulate and if it exceeds some sane limit like 10^9, maybe ERR?
                   The problem doesn't specify limits on count values.
                   However, printing billions of chars is impractical.
                   Let's assume test cases have reasonable counts.
                   We'll parse carefully. */
                num = ULLONG_MAX; /* saturate */
                /* skip remaining digits */
                while (i < len && isdigit((unsigned char)s[i])) i++;
                break;
            }
            num = num * 10 + (s[i] - '0');
            i++;
        }
        
        if (num == 0) {
            return -1; /* Should not happen since first digit != '0', but double check */
        }
        
        /* Now expect a letter */
        if (i >= len) {
            return -1; /* Missing letter after count */
        }
        
        if (!is_letter((unsigned char)s[i])) {
            return -1;
        }
        
        char ch = s[i];
        i++;
        
        /* Print the character num times */
        /* To avoid excessive output for very large num, we might want to guard,
           but per spec we should decode correctly. Assuming tests are reasonable. */
        for (unsigned long long k = 0; k < num; k++) {
            putchar(ch);
        }
    }
    
    printf("\n");
    return 0;
}

int main(void) {
    char *line = NULL;
    size_t linecap = 0;
    ssize_t linelen;
    
    while ((linelen = getline(&line, &linecap, stdin)) != -1) {
        /* Remove trailing newline if present */
        if (linelen > 0 && line[linelen - 1] == '\n') {
            line[--linelen] = '\0';
        }
        
        /* Skip completely empty lines */
        if (linelen == 0) {
            continue;
        }
        
        /* Expect format: <command> <space> <rest> */
        if (linelen < 2) {
            /* Invalid format, but what to do? Spec says each input line is "E <s>" or "D <s>".
               If malformed, perhaps ignore or treat as error? 
               The spec doesn't explicitly say what to do for malformed command lines.
               However, "Skip completely empty lines" implies other non-empty lines are processed.
               Let's assume well-formed input except for the content of s which might make D fail.
               If the line doesn't start with E or D followed by space, it's ambiguous.
               Given the strict examples, let's assume valid commands. 
               But to be safe, if not matching pattern, maybe print nothing or ERR?
               The task focuses on E/D semantics. Let's assume inputs are well-formed commands.
               If somehow we get bad prefix, we can skip or error. 
               Let's check: first char must be 'E' or 'D', second must be ' '. */
            
            /* If we reach here, linelen >= 1 but < 2 means just one char. 
               Not a valid command format. Let's skip or print ERR? 
               Spec doesn't cover this. I'll skip silently as it's not a valid command line. */
            continue;
        }
        
        char cmd = line[0];
        if (line[1] != ' ') {
            /* Not a valid command format */
            continue;
        }
        
        const char *arg = line + 2;
        size_t arglen = linelen - 2;
        
        if (cmd == 'E') {
            encode(arg, arglen);
        } else if (cmd == 'D') {
            if (decode(arg, arglen) != 0) {
                printf("ERR\n");
            }
        }
        /* Other commands ignored */
    }
    
    free(line);
    return 0;
}
