#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    const char *s;
    size_t len;
} Word;

static void wrap_and_print(int W, Word *words, size_t wcount, int *have_output_para) {
    if (wcount == 0) return;
    if (*have_output_para) {
        putchar('\n');
    }
    char *outline = malloc((size_t)W + 1);
    if (!outline) return;
    size_t outlen = 0;
    for (size_t i = 0; i < wcount; i++) {
        const char *ws = words[i].s;
        size_t wl = words[i].len;
        if (wl <= (size_t)W) {
            if (outlen == 0) {
                memcpy(outline, ws, wl);
                outlen = wl;
            } else {
                if (outlen + 1 + wl <= (size_t)W) {
                    outline[outlen] = ' ';
                    outlen++;
                    memcpy(outline + outlen, ws, wl);
                    outlen += wl;
                } else {
                    outline[outlen] = '\0';
                    printf("%s\n", outline);
                    memcpy(outline, ws, wl);
                    outlen = wl;
                }
            }
        } else {
            if (outlen > 0) {
                outline[outlen] = '\0';
                printf("%s\n", outline);
                outlen = 0;
            }
            size_t remaining = wl;
            const char *p = ws;
            while (remaining >= (size_t)W) {
                fwrite(p, 1, (size_t)W, stdout);
                putchar('\n');
                p += W;
                remaining -= (size_t)W;
            }
            if (remaining > 0) {
                memcpy(outline, p, remaining);
                outlen = remaining;
            } else {
                outlen = 0;
            }
        }
    }
    if (outlen > 0) {
        outline[outlen] = '\0';
        printf("%s\n", outline);
    }
    free(outline);
    *have_output_para = 1;
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t len = getline(&line, &cap, stdin);
    if (len < 0) {
        printf("ERR\n");
        free(line);
        return 0;
    }
    while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
        line[--len] = '\0';
    }
    int valid = 1;
    if (len == 0) valid = 0;
    else {
        if (line[0] == '0') valid = 0;
        for (ssize_t i = 0; i < len; i++) {
            if (!isdigit((unsigned char)line[i])) { valid = 0; break; }
        }
    }
    int W = 0;
    if (valid) {
        long v = 0;
        for (ssize_t i = 0; i < len; i++) {
            v = v * 10 + (line[i] - '0');
            if (v > 1000000) { valid = 0; break; }
        }
        if (valid && (v < 1 || v > 200)) valid = 0;
        W = (int)v;
    }
    if (!valid) {
        printf("ERR\n");
        free(line);
        return 0;
    }
    free(line);

    size_t total = 0, alloc = 4096;
    char *buf = malloc(alloc);
    if (!buf) return 0;
    char tmp[4096];
    size_t n;
    while ((n = fread(tmp, 1, sizeof(tmp), stdin)) > 0) {
        if (total + n + 1 > alloc) {
            while (total + n + 1 > alloc) alloc *= 2;
            char *nb = realloc(buf, alloc);
            if (!nb) { free(buf); return 0; }
            buf = nb;
        }
        memcpy(buf + total, tmp, n);
        total += n;
    }
    buf[total] = '\0';

    Word *words = NULL;
    size_t wcount = 0, wcap = 0;
    int have_output_para = 0;
    int in_para = 0;

    char *p = buf;
    char *end = buf + total;

    while (p <= end) {
        char *line_start = p;
        char *line_end = p;
        while (line_end < end && *line_end != '\n') line_end++;
        // line is [line_start, line_end)
        // check if line has any non-space char
        int has_word = 0;
        for (char *q = line_start; q < line_end; q++) {
            if (*q != ' ') { has_word = 1; break; }
        }
        if (!has_word) {
            if (in_para) {
                wrap_and_print(W, words, wcount, &have_output_para);
                wcount = 0;
                in_para = 0;
            }
        } else {
            in_para = 1;
            // extract words: split by space
            char *q = line_start;
            while (q < line_end) {
                while (q < line_end && *q == ' ') q++;
                if (q >= line_end) break;
                char *ws = q;
                while (q < line_end && *q != ' ') q++;
                size_t wl = (size_t)(q - ws);
                if (wcount == wcap) {
                    wcap = wcap ? wcap * 2 : 64;
                    Word *nw = realloc(words, wcap * sizeof(Word));
                    if (!nw) { free(words); free(buf); return 0; }
                    words = nw;
                }
                words[wcount].s = ws;
                words[wcount].len = wl;
                wcount++;
            }
        }
        if (line_end >= end) break;
        p = line_end + 1;
    }

    if (in_para) {
        wrap_and_print(W, words, wcount, &have_output_para);
    }

    free(words);
    free(buf);
    return 0;
}
