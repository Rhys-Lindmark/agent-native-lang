#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdint.h>

/* Check if a string is a valid base specification: decimal integer 2-36, no leading zeros, no sign */
static int check_base(const char *s) {
    if (s == NULL || s[0] == '\0') return -1;
    
    /* Must be all digits */
    for (int i = 0; s[i]; i++) {
        if (!isdigit((unsigned char)s[i])) return -1;
    }
    
    /* No leading zeros unless the number is just "0" (but bases must be 2-36, so "0" is invalid anyway) */
    if (s[0] == '0' && s[1] != '\0') return -1;
    
    /* Parse as integer */
    long val = strtol(s, NULL, 10);
    if (val < 2 || val > 36) return -1;
    
    return (int)val;
}

/* Convert a digit character to its value in base F. Returns -1 if invalid. */
static int char_to_val(char c, int base) {
    int v;
    if (c >= '0' && c <= '9') {
        v = c - '0';
    } else if (c >= 'a' && c <= 'z') {
        v = c - 'a' + 10;
    } else if (c >= 'A' && c <= 'Z') {
        v = c - 'A' + 10;
    } else {
        return -1;
    }
    if (v >= base) return -1;
    return v;
}

/* Convert D from base F to a uint64_t value. 
   Returns:
     0 on success (value stored in *result)
     1 on OVERFLOW (value would be >= 2^64)
     2 on ERR (invalid digit)
*/
static int convert_to_u64(const char *d, int f, uint64_t *result) {
    if (d == NULL || d[0] == '\0') return 2;
    
    uint64_t val = 0;
    const uint64_t max_before_mul = UINT64_MAX / (uint64_t)f;
    
    for (int i = 0; d[i]; i++) {
        int v = char_to_val(d[i], f);
        if (v < 0) return 2; /* ERR */
        
        /* Check overflow before multiplication */
        if (val > max_before_mul) {
            return 1; /* OVERFLOW */
        }
        val *= (uint64_t)f;
        
        /* Check overflow after addition */
        if (UINT64_MAX - val < (uint64_t)v) {
            return 1; /* OVERFLOW */
        }
        val += (uint64_t)v;
    }
    
    *result = val;
    return 0;
}

/* Print value in base t using lowercase letters, no leading zeros. Zero prints "0". */
static void print_in_base(uint64_t val, int t) {
    if (val == 0) {
        printf("0\n");
        return;
    }
    
    char buf[72]; /* Enough for binary representation of uint64_t */
    int idx = 0;
    
    while (val > 0) {
        int digit = (int)(val % (uint64_t)t);
        if (digit < 10) {
            buf[idx++] = '0' + digit;
        } else {
            buf[idx++] = 'a' + (digit - 10);
        }
        val /= (uint64_t)t;
    }
    
    /* Reverse and print */
    for (int i = idx - 1; i >= 0; i--) {
        putchar(buf[i]);
    }
    putchar('\n');
}

int main(void) {
    char line[1024];
    
    while (fgets(line, sizeof(line), stdin)) {
        /* Remove trailing newline if present */
        size_t len = strlen(line);
        if (len > 0 && line[len-1] == '\n') {
            line[len-1] = '\0';
            len--;
        }
        
        /* Skip empty lines? The problem says "Each non-empty input line", but let's handle gracefully.
           Actually, re-reading: "Each non-empty input line is F T D". So empty lines might not occur,
           but if they do, we should probably skip or treat as error? Let's assume well-formed input
           except for the cases described. If line is empty after stripping newline, it's not a valid
           three-token line, so ERR. But fgets on an empty file returns NULL. If there's a blank line,
           line becomes "" after stripping \n. That has 0 tokens, not 3, so ERR.
        */
        
        /* Tokenize by single spaces. We need exactly 3 tokens separated by single spaces.
           This means no leading/trailing spaces, no multiple spaces between tokens.
           
           Approach: manually parse to ensure strict format.
        */
        
        /* Find first space */
        char *p1 = strchr(line, ' ');
        if (p1 == NULL) {
            printf("ERR\n");
            continue;
        }
        /* Ensure p1 is not at start (no leading space) and not followed by another space immediately 
           unless that's part of next token... wait, tokens are separated by SINGLE spaces.
           So between F and T there is exactly one space. Between T and D exactly one space.
           And no other spaces.
        */
        
        /* Check no leading space */
        if (line[0] == ' ') {
            printf("ERR\n");
            continue;
        }
        
        /* Extract F: from line to p1 */
        size_t f_len = p1 - line;
        char f_str[8];
        if (f_len >= sizeof(f_str)) {
            printf("ERR\n");
            continue;
        }
        memcpy(f_str, line, f_len);
        f_str[f_len] = '\0';
        
        /* After first space, find second space for T */
        char *p2 = strchr(p1 + 1, ' ');
        if (p2 == NULL) {
            printf("ERR\n");
            continue;
        }
        
        /* Check no double space between F and T: p1+1 should not be space */
        if (p1[1] == ' ') {
            printf("ERR\n");
            continue;
        }
        
        /* Extract T: from p1+1 to p2 */
        size_t t_len = p2 - (p1 + 1);
        char t_str[8];
        if (t_len >= sizeof(t_str)) {
            printf("ERR\n");
            continue;
        }
        memcpy(t_str, p1 + 1, t_len);
        t_str[t_len] = '\0';
        
        /* D starts after p2 */
        char *d_ptr = p2 + 1;
        
        /* Check no double space between T and D */
        if (*d_ptr == ' ') {
            printf("ERR\n");
            continue;
        }
        
        /* Check no more spaces in D */
        if (strchr(d_ptr, ' ') != NULL) {
            printf("ERR\n");
            continue;
        }
        
        /* Now validate F and T as bases */
        int F = check_base(f_str);
        int T = check_base(t_str);
        
        if (F < 0 || T < 0) {
            printf("ERR\n");
            continue;
        }
        
        /* Validate D and convert */
        uint64_t result;
        int status = convert_to_u64(d_ptr, F, &result);
        
        if (status == 2) {
            printf("ERR\n");
        } else if (status == 1) {
            printf("OVERFLOW\n");
        } else {
            print_in_base(result, T);
        }
    }
    
    return 0;
}
