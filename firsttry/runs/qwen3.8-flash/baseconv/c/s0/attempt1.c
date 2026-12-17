#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <errno.h>

/* Helper to check if a string is a valid decimal integer in [2, 36] without leading zeros or sign */
static int is_valid_base(const char *s) {
    if (!s || *s == '\0') return 0;
    
    /* Check for non-digit characters */
    const char *p = s;
    while (*p) {
        if (!isdigit((unsigned char)*p)) return 0;
        p++;
    }
    
    /* Check for leading zeros: "0" is invalid as base (min 2), and "01" etc. are invalid */
    if (s[0] == '0') return 0;
    
    /* Convert to long to check range */
    errno = 0;
    char *endptr;
    long val = strtol(s, &endptr, 10);
    if (errno != 0 || *endptr != '\0') return 0;
    
    if (val < 2 || val > 36) return 0;
    
    return 1;
}

/* Get numeric value of a digit character in given base. Returns -1 if invalid. */
static int digit_value(char c, int base) {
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

/* 
 * Parse D from base F into a uint64_t.
 * Returns:
 *   0 on success, sets *result
 *   1 on ERR (invalid digit or format issues handled by caller mostly, but here we check digits)
 *   2 on OVERFLOW
 */
static int parse_number(const char *d_str, int base_f, unsigned long long *result) {
    if (!d_str || *d_str == '\0') return 1; /* ERR: empty D */
    
    unsigned long long val = 0;
    const char *p = d_str;
    
    while (*p) {
        int dv = digit_value(*p, base_f);
        if (dv < 0) {
            return 1; /* ERR: invalid digit for this base */
        }
        
        /* Check overflow before multiplication: val * base_f + dv >= 2^64? */
        /* We use UINT64_MAX which is 2^64 - 1 */
        if (val > (UINT64_MAX - dv) / (unsigned long long)base_f) {
            return 2; /* OVERFLOW */
        }
        
        val = val * (unsigned long long)base_f + (unsigned long long)dv;
        p++;
    }
    
    *result = val;
    return 0;
}

/* Convert a uint64_t value to a string in the given base, lowercase letters. */
static void convert_to_base(unsigned long long val, int base_t, char *out, size_t out_size) {
    if (val == 0) {
        strncpy(out, "0", out_size);
        out[out_size - 1] = '\0';
        return;
    }
    
    char temp[65]; /* Enough for binary representation of 64-bit number plus null */
    int idx = 0;
    
    while (val > 0) {
        int rem = val % base_t;
        val /= base_t;
        if (rem < 10) {
            temp[idx++] = '0' + rem;
        } else {
            temp[idx++] = 'a' + (rem - 10);
        }
    }
    
    /* Reverse into out */
    size_t len = idx;
    if (len >= out_size) {
        /* Should not happen with our buffer sizes, but safety */
        len = out_size - 1;
    }
    
    for (size_t i = 0; i < len; i++) {
        out[i] = temp[len - 1 - i];
    }
    out[len] = '\0';
}

int main(void) {
    char line[4096];
    
    while (fgets(line, sizeof(line), stdin)) {
        /* Remove trailing newline/carriage return */
        size_t len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }
        
        /* Skip empty lines? The problem says "Each non-empty input line". 
           If the line is empty after stripping, it's effectively an empty line.
           However, fgets might read just "\n". Let's treat empty lines as potentially causing ERR 
           because they don't have 3 tokens. Or should we skip them?
           "Each non-empty input line is F T D". This implies empty lines are not processed or result in nothing?
           Usually, competitive programming problems ignore empty lines or expect no output for them.
           But let's look at tokenization. If we tokenize an empty string, we get 0 tokens -> ERR?
           The prompt says "A line that does not have exactly three tokens prints ERR."
           An empty line has 0 tokens. So it should print ERR.
           However, often "non-empty" implies we only process those. Let's assume if the original line was just whitespace/newline, 
           it might be considered empty. 
           Let's stick to strict token counting. If tokens != 3, ERR.
        */
        
        /* Tokenize by single spaces. Note: multiple spaces would create empty tokens if using simple split, 
           but the problem says "tokens separated by single spaces". 
           So we can split by space. If there are consecutive spaces, it's malformed? 
           "F T D (tokens separated by single spaces)". This implies exactly one space between tokens.
           Leading/trailing spaces? Not mentioned. 
           Let's parse carefully.
        */
        
        char f_str[128], t_str[128], d_str[4096];
        int matched = sscanf(line, "%127s %127s %4095s", f_str, t_str, d_str);
        
        /* sscanf returns number of items successfully read. 
           If there are extra spaces or fewer/more tokens, it might still match 3 if the first 3 chunks are valid.
           But we need EXACTLY three tokens separated by single spaces.
           
           Better approach: Manual splitting to ensure exact structure.
        */
        
        /* Reset and do manual check */
        f_str[0] = '\0';
        t_str[0] = '\0';
        d_str[0] = '\0';
        
        int num_tokens = 0;
        char *p = line;
        char *token_starts[3];
        char *token_ends[3];
        
        while (*p) {
            /* Skip any leading spaces? No, "separated by single spaces" usually implies no leading/trailing spaces 
               in well-formed input, but we must detect errors. 
               If the line starts with a space, then the first "token" is empty or we have leading whitespace.
               Let's assume standard behavior: tokens are maximal sequences of non-space chars separated by single spaces.
               
               Actually, let's just split by space and check count.
            */
            
            /* Find start of token */
            while (*p == ' ') p++;
            if (*p == '\0') break;
            
            char *start = p;
            while (*p != '\0' && *p != ' ') p++;
            char *end = p;
            
            if (num_tokens < 3) {
                token_starts[num_tokens] = start;
                token_ends[num_tokens] = end;
                num_tokens++;
            } else {
                /* More than 3 tokens */
                num_tokens++; /* Just increment to know it's > 3 */
            }
        }
        
        if (num_tokens != 3) {
            printf("ERR\n");
            continue;
        }
        
        /* Extract tokens */
        size_t flen = token_ends[0] - token_starts[0];
        size_t tlen = token_ends[1] - token_starts[1];
        size_t dlen = token_ends[2] - token_starts[2];
        
        if (flen >= sizeof(f_str) || tlen >= sizeof(t_str) || dlen >= sizeof(d_str)) {
            printf("ERR\n");
            continue;
        }
        
        memcpy(f_str, token_starts[0], flen);
        f_str[flen] = '\0';
        memcpy(t_str, token_starts[1], tlen);
        t_str[tlen] = '\0';
        memcpy(d_str, token_starts[2], dlen);
        d_str[dlen] = '\0';
        
        /* Validate F and T */
        if (!is_valid_base(f_str) || !is_valid_base(t_str)) {
            printf("ERR\n");
            continue;
        }
        
        int base_f = atoi(f_str);
        int base_t = atoi(t_str);
        
        /* Parse D */
        unsigned long long value;
        int status = parse_number(d_str, base_f, &value);
        
        if (status == 1) {
            printf("ERR\n");
        } else if (status == 2) {
            printf("OVERFLOW\n");
        } else {
            char out_buf[65];
            convert_to_base(value, base_t, out_buf, sizeof(out_buf));
            printf("%s\n", out_buf);
        }
    }
    
    return 0;
}
