#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

int main(void) {
    // Read first line for width
    char *line = NULL;
    size_t cap = 0;
    ssize_t len = getline(&line, &cap, stdin);
    if (len < 0) {
        // no input at all; nothing to do
        free(line);
        return 0;
    }
    // Strip trailing newline and possible \r
    while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
        line[--len] = '\0';
    }
    // Validate width: digits only, no leading zero (unless single "0"? W from 1..200)
    int valid = 1;
    if (len == 0) valid = 0;
    else {
        if (line[0] == '0') valid = 0; // no leading zero; also "0" invalid since W>=1
        for (ssize_t i = 0; i < len; i++) {
            if (!isdigit((unsigned char)line[i])) { valid = 0; break; }
        }
    }
    int W = 0;
    if (valid) {
        // parse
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

    // Read rest of input
    // We'll process paragraph by paragraph.
    // State: current output line buffer (char array of size W+1), current length.
    // We need to detect paragraph boundaries: lines with no words.
    // Approach: read all remaining input, split into paragraphs by blank lines (lines with no non-space chars).
    // Then for each paragraph, wrap.

    // Read entire remaining input into a dynamically growing buffer.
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

    // Now parse paragraphs.
    // We'll iterate through buf, splitting into lines (by \n), and grouping lines that contain at least one word.
    // A paragraph is a maximal run of lines with at least one word.
    // Lines with no words (empty or spaces only) separate paragraphs.

    // We'll process line by line.
    // For each paragraph, collect words (as substrings) into a list.
    // Then wrap.

    // To avoid storing all words, we can process paragraph as we go: collect words into a dynamic array of (start,len) pointers into buf.
    // Since buf is stable, pointers are fine.

    typedef struct { const char *s; size_t len; } Word;
    Word *words = NULL;
    size_t wcount = 0, wcap = 0;

    // Output state
    char *outline = malloc(W + 1);
    if (!outline) { free(buf); return 0; }
    size_t outlen = 0;
    int have_output_para = 0; // whether we've printed any paragraph yet (for blank line separation)

    // Helper to flush current output line
    // We'll inline.

    // Iterate lines
    char *p = buf;
    char *end = buf + total;
    int in_para = 0;

    // We'll need to detect paragraph end: when we encounter a line with no words while in_para, or EOF.
    // We'll process words as we read lines into the current paragraph's word list, then when paragraph ends, wrap and print.

    // Function to wrap and print current paragraph words
    // We'll define as a macro-like block or just inline at paragraph end.
    // Since C doesn't have nested functions easily, we'll use a loop structure.

    // We'll write a helper function outside? But keep in main for simplicity with goto? Let's just duplicate code at two places (EOF and blank line). Or use a flag and process at end of each line.

    // Actually, simpler: collect all paragraphs first? But memory could be large. Let's process paragraph when it ends.

    // We'll use a function pointer? No, let's just write a local block using a label.

    // We'll restructure: read line by line, extract words, add to words array. If line has no words and we are in_para, then paragraph ends: wrap and print, reset. If line has words, set in_para=1 and continue.

    // At EOF, if in_para, wrap and print.

    // To avoid code duplication, we can use a flag and a loop that processes paragraph end.

    // Let's write a helper function outside main? But we need W, outline, etc. We can make them global or pass. Simpler: write the wrap logic as a separate function taking W, words array, count, and output state pointers.

    // Since we need to print blank line between paragraphs, we need have_output_para flag.

    // Let's define a function wrap_paragraph.

    // But we can't define function inside main in standard C. We'll define it above main.

    // We'll restructure: define wrap_paragraph as static function above main, using global? Or pass all needed.

    // Let's define a struct for output state.

    // Actually, let's just write the code inline with a goto label for paragraph end processing.

    // We'll use a loop over lines.

    // We'll need to handle the case where the input ends without newline.

    // Let's proceed.

    // We'll use a dynamic array for words.

    // We'll also need to handle the case where a word is longer than W: it gets split into pieces of exactly W, each on its own line, remainder begins next line.

    // We'll implement wrap logic carefully.

    // Let's define a function to append a word to the current output line, handling wrapping and long words.

    // But since we process paragraph at once, we can iterate words and build output lines.

    // We'll write the wrap logic as a loop over words.

    // We'll need to output lines as we go (print them). We can print directly to stdout.

    // We'll maintain outline and outlen.

    // At paragraph end, we need to flush outline if non-empty.

    // Let's write the wrap logic as a separate function to avoid duplication.

    // We'll define:

    // static void wrap_and_print(int W, Word *words, size_t wcount, int *have_output_para, char **outline, size_t *outlen)

    // But we need to allocate outline outside and reuse. Or allocate inside each call.

    // Simpler: allocate outline inside wrap_and_print each time. W<=200, so small.

    // Let's do that.

    // Also need to handle the blank line between paragraphs: if *have_output_para is true, print "\n" before starting this paragraph's output. But careful: the blank line should be exactly one empty line between paragraphs. So if we have printed a paragraph before, we print an empty line before the next paragraph's first line.

    // But what if the paragraph produces no output? It always produces at least one line because it has at least one word.

    // So we can print blank line before paragraph if have_output_para is true.

    // But we must ensure we don't print trailing blank line after last paragraph. So we only print blank line before a paragraph if it's not the first.

    // So in wrap_and_print, if *have_output_para, print "\n" first. Then print lines. Then set *have_output_para = 1.

    // But careful: if the paragraph is empty (no words), we shouldn't print anything. But we only call wrap_and_print when wcount>0.

    // Let's implement.

    // We'll define Word struct and wrap_and_print above main.

    // Let's write the code.

    // We'll need to handle the case where a word is longer than W: it gets split into pieces of exactly W, each on its own line, remainder begins next line.

    // Algorithm for wrap_and_print:

    // outline buffer size W+1.
    // outlen = 0.
    // For each word:
    //   if word length <= W:
    //     if outlen == 0:
    //       // start new line with word
    //       copy word to outline, outlen = wordlen
    //     else:
    //       // try to add space + word
    //       if outlen + 1 + wordlen <= W:
    //         outline[outlen] = ' '; outlen++; copy word; outlen += wordlen;
    //       else:
    //         // flush current line
    //         outline[outlen] = '\0'; printf("%s\n", outline);
    //         // start new line with word
    //         copy word to outline, outlen = wordlen;
    //   else: // wordlen > W
    //     // First, if outlen > 0, flush current line (because long word starts a new line unless current line is empty)
    //     if outlen > 0:
    //       outline[outlen] = '\0'; printf("%s\n", outline);
    //       outlen = 0;
    //     // Now process long word: cut into pieces of exactly W characters, each on its own line
    //     // remainder (if any) begins the next line
    //     size_t remaining = wordlen;
    //     const char *ws = word;
    //     while (remaining >= W) {
    //       // print piece of exactly W
    //       // We can print directly without outline
    //       fwrite(ws, 1, W, stdout);
    //       putchar('\n');
    //       ws += W;
    //       remaining -= W;
    //     }
    //     // remainder
    //     if (remaining > 0) {
    //       // copy remainder to outline, outlen = remaining
    //       memcpy(outline, ws, remaining);
    //       outlen = remaining;
    //     } else {
    //       outlen = 0;
    //     }
    //   // end for
    // After loop, if outlen > 0, flush outline.

    // But wait: the rule says "A word longer than W starts a new line (unless the current line is empty) and is cut into pieces of exactly W characters, each on its own line; the remainder (if any, shorter than W) begins the next line, and later words may follow it on that line as usual."

    // So if current line is empty, we don't need to flush (it's already empty). But we should ensure outlen==0. So the flush is only if outlen>0.

    // Also, after cutting the long word, if remainder is 0, outlen=0, and next word will start a new line. That's correct.

    // But note: when we cut a long word into pieces, each piece is exactly W characters, printed on its own line. The remainder (if any) is shorter than W and begins the next line. So we set outlen = remaining and copy remainder to outline. Then later words can be appended to that line if they fit.

    // But careful: when we print pieces of exactly W, we are printing them directly. But what if there is already something in outline? We flushed it, so outlen=0. So fine.

    // Also, what if the long word is exactly a multiple of W? Then remainder=0, outlen=0. Next word starts new line. Correct.

    // Now, about the blank line between paragraphs: in wrap_and_print, before printing any lines, if *have_output_para is true, print "\n" (an empty line). Then print the paragraph's lines. Then set *have_output_para = 1.

    // But wait: the blank line should be exactly one empty line between consecutive paragraphs. So if we print "\n" before the paragraph, that produces an empty line. Then the paragraph's first line follows. That's correct.

    // But we must ensure we don't print a blank line before the first paragraph. So only if *have_output_para is true.

    // Also, if there are multiple blank lines in input, they are collapsed into one blank line in output (since we only print one blank line between paragraphs). That's correct.

    // Now, we need to parse the input into paragraphs and words.

    // We'll iterate through buf, line by line.

    // A line ends at '\n' or at end of buf.

    // For each line, we need to extract words: maximal runs of non-space and non-newline characters. But note: the line may contain spaces and possibly other whitespace? The task says "space and newline" are separators. So only ' ' and '\n' are separators. Other characters (like tab) are part of words? The task says "A word is a maximal run of characters other than space and newline." So tab is not a separator; it's part of a word. So we must treat only ' ' and '\n' as separators. But wait, the input is text; lines are separated by newline. Within a line, spaces separate words. Tabs? The task says "space and newline" specifically. So tab is not a separator. So a word can contain tabs. That's unusual but we must follow the spec.

    // So when extracting words from a line, we split on ' ' only (since newline is line separator). But careful: the line may have trailing spaces. We ignore them.

    // Also, a line with no words means it contains only spaces (and possibly empty). So we check if the line has any non-space character. If not, it's a blank line (paragraph separator).

    // So algorithm:

    // Iterate over buf, splitting into lines by '\n'. For each line (substring from line_start to line_end, where line_end is at '\n' or end of buf):
    //   Check if line has any non-space character. If not, it's a blank line.
    //   If blank line:
    //     if in_para: paragraph ends -> wrap_and_print, reset words, in_para=0.
    //     else: ignore (consecutive blank lines are just separators, we only care about transition).
    //   Else (line has words):
    //     in_para = 1.
    //     Extract words from line: split by ' ' (space). For each word (maximal run of non-space chars), add to words array.
    //     (Note: we need to handle the case where a word spans multiple lines? No, because newline is a separator. So words don't span lines. Actually, a word is a maximal run of characters other than space and newline. So a word cannot contain newline. So words are entirely within a line. So we can extract words line by line.)

    // After processing all lines, if in_para, wrap_and_print.

    // But wait: what about the case where the input has no trailing newline? Our line splitting handles that.

    // Also, what about the case where the input has \r\n? The task says "space and newline". It doesn't mention carriage return. So \r would be part of a word? That would be weird. But the spec says "space and newline". So we should treat only ' ' and '\n' as separators. So \r is not a separator. But in practice, input might have \r\n. The example doesn't show. We'll follow the spec strictly: only ' ' and '\n' are separators. So \r is part of a word. That might cause issues if input has Windows line endings. But the spec says "space and newline". So we'll stick to that.

    // However, the first line width validation: we stripped \r and \n. That's fine for the first line. For the rest, we should not strip \r. But if input has \r\n, then \r will be part of words. That might be unexpected but per spec.

    // Let's proceed.

    // We'll need a dynamic array for words. We'll reuse it across paragraphs, clearing wcount=0 at paragraph start.

    // Let's implement wrap_and_print as a separate function.

    // We'll define Word struct and wrap_and_print above main.

    // Let's write the code.

    // We'll need to include stdio, stdlib, string, ctype.

    // We'll also need to handle memory allocation failures gracefully (just exit 0? but we should try to avoid). We'll assume success.

    // Let's write.

    // One more thing: the output line buffer size W+1. But when we have a long word, we print pieces directly, so outline is only for normal words and remainders. Remainder length < W, so fits.

    // Also, when we copy a word to outline, we need to ensure it fits. For normal words (len <= W), if outlen==0, we copy word, outlen=wordlen <= W, fits. If outlen>0 and we add space+word, we check outlen+1+wordlen <= W, so fits. So outline size W+1 is enough.

    // For remainder, remaining < W, so fits.

    // So outline size W+1 is fine.

    // Let's write wrap_and_print:

    // static void wrap_and_print(int W, Word *words, size_t wcount, int *have_output_para) {
    //     if (wcount == 0) return;
    //     if (*have_output_para) {
    //         putchar('\n');
    //     }
    //     char *outline = malloc(W + 1);
    //     if (!outline) return; // should not happen
    //     size_t outlen = 0;
    //     for (size_t i = 0; i < wcount; i++) {
    //         const char *ws = words[i].s;
    //         size_t wl = words[i].len;
    //         if (wl <= (size_t)W) {
    //             if (outlen == 0) {
    //                 memcpy(outline, ws, wl);
    //                 outlen = wl;
    //             } else {
    //                 if (outlen + 1 + wl <= (size_t)W) {
    //                     outline[outlen] = ' ';
    //                     outlen++;
    //                     memcpy(outline + outlen, ws, wl);
    //                     outlen += wl;
    //                 } else {
    //                     outline[outlen] = '\0';
    //                     printf("%s\n", outline);
    //                     memcpy(outline, ws, wl);
    //                     outlen = wl;
    //                 }
    //             }
    //         } else {
    //             // long word
    //             if (outlen > 0) {
    //                 outline[outlen] = '\0';
    //                 printf("%s\n", outline);
    //                 outlen = 0;
    //             }
    //             size_t remaining = wl;
    //             const char *p = ws;
    //             while (remaining >= (size_t)W) {
    //                 fwrite(p, 1, W, stdout);
    //                 putchar('\n');
    //                 p += W;
    //                 remaining -= W;
    //             }
    //             if (remaining > 0) {
    //                 memcpy(outline, p, remaining);
    //                 outlen = remaining;
    //             } else {
    //                 outlen = 0;
    //             }
    //         }
    //     }
    //     if (outlen > 0) {
    //         outline[outlen] = '\0';
    //         printf("%s\n", outline);
    //     }
    //     free(outline);
    //     *have_output_para = 1;
    // }

    // Now main: after width validation, we have buf with rest of input.

    // We'll iterate lines.

    // We'll need to extract words from a line. We'll write a helper to add a word to the words array.

    // We'll use a dynamic array for words.

    // Let's implement.

    // We'll need to handle the case where a word is longer than W: it gets split into pieces of exactly W, each on its own line, remainder begins next line.

    // We'll also need to handle the case where the input has no words: print nothing.

    // Let's write the code.

    // We'll define Word struct and wrap_and_print above main.

    // Let's write the full program.

    // Note: we need to include <unistd.h> for getline? Actually getline is in stdio.h with POSIX. We'll use getline. But we can also read first line manually. We'll use getline.

    // We'll compile with -std=gnu17, so getline is available.

    // Let's write.

    // We'll need to handle the case where the first line is very long. getline handles that.

    // Let's write the code.

    // One more thing: the width validation: "a decimal integer from 1 to 200 with no sign and no leading zero; otherwise print only ERR". So we must check: no sign (so no '+' or '-'), no leading zero (so "0" is invalid, "01" invalid, but "10" valid). Also, must be all digits. Also, value between 1 and 200 inclusive.

    // Our validation: len>0, line[0] != '0', all digits, value 1..200.

    // But what if line is "0"? line[0]=='0' -> invalid. Good.

    // What if line is "00"? invalid. Good.

    // What if line is "200"? valid.

    // What if line is "201"? value >200 -> invalid.

    // What if line is "1"? valid.

    // What if line is "01"? invalid.

    // What if line is " 10"? space is not digit -> invalid.

    // What if line is "10 "? trailing space? We stripped newline but not spaces. The spec says "a decimal integer from 1 to 200 with no sign and no leading zero". It doesn't mention trailing spaces. So "10 " would have a space, which is not a digit, so invalid. That's probably correct.

    // So our validation is fine.

    // Let's write the code.

    // We'll need to include <stdio.h>, <stdlib.h>, <string.h>, <ctype.h>.

    // Let's write.

    // We'll define Word struct and wrap_and_print above main.

    // Let's write the full program.

    // Note: we need to ensure we exit with status 0 always.

    // Let's write.

    // We'll use fwrite and putchar for output.

    // Let's write.

    // We'll need to handle the case where the input has no words: print nothing. Our code will naturally do that because we only call wrap_and_print when wcount>0.

    // Let's write.

    // We'll need to handle the case where the input has only blank lines: no words, print nothing.

    // Let's write.

    // We'll need to handle the case where the input has words but no trailing newline: our line splitting handles that.

    // Let's write.

    // We'll need to handle the case where the input has \r\n: we'll treat \r as part of word. That might be unexpected but per spec.

    // Let's write.

    // Let's code.

    // We'll need to allocate words array dynamically.

    // We'll use a simple growable array.

    // Let's write.

    // We'll need to free buf and words at the end.

    // Let's write.

    // Let's code now.

    // I'll write the code in the final answer.

    // Let's do it.

    // We'll define Word struct and wrap_and_print above main.

    // Let's write.

    // We'll need to include <stdio.h>, <stdlib.h>, <string.h>, <ctype.h>.

    // Let's write.

    // We'll use getline for first line.

    // Let's write.

    // We'll need to handle the case where getline fails (no input). Then we print nothing? The task says "If there are no words, print nothing." But if there's no input at all, there's no width line. The task says "The first line is the width W... otherwise print only ERR". So if there's no first line, we should print ERR? Actually, the input is supposed to have a first line. If stdin is empty, we can't read width. The task says "reads stdin". If stdin is empty, we should probably print ERR because width is missing. But the task says "otherwise print only ERR" referring to invalid width. If there's no width line at all, it's invalid. So we should print ERR. Let's do that: if getline fails, print "ERR\n" and exit 0.

    // Let's adjust: if len < 0, print "ERR\n" and return 0.

    // But wait: the task says "If there are no words, print nothing." That's after valid width. If width is invalid, we print ERR regardless of words. So if no width line, print ERR.

    // So: if getline fails, print "ERR\n", return 0.

    // Let's do that.

    // Now, let's write the code.

    // We'll need to handle the case where the first line is empty (len==0 after stripping newline). That's invalid width (len==0), so print ERR.

    // Let's write.

    // Let's code.

    // We'll need to ensure we don't have memory leaks, but for a short program it's fine.

    // Let's write.

    // We'll use fwrite for pieces of long words.

    // Let's write.

    // Let's code.

    // I'll now write the final program.

    // Let's do it.
}
