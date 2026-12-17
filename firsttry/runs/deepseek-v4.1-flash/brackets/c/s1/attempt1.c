#include <stdio.h>
#include <string.h>

int main(void) {
    char line[100000];
    while (fgets(line, sizeof(line), stdin)) {
        size_t len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }
        if (len == 0) continue;

        char stack[100000];
        int colstack[100000];
        int top = -1;
        int maxdepth = 0;
        int errcol = 0;

        for (size_t i = 0; i < len; i++) {
            char ch = line[i];
            int col = (int)i + 1;
            char open = 0, close = 0;
            if (ch == '(') { open = '('; close = ')'; }
            else if (ch == '[') { open = '['; close = ']'; }
            else if (ch == '{') { open = '{'; close = '}'; }
            else if (ch == '<') { open = '<'; close = '>'; }

            if (open) {
                top++;
                stack[top] = open;
                colstack[top] = col;
                if (top + 1 > maxdepth) maxdepth = top + 1;
            } else if (ch == ')' || ch == ']' || ch == '}' || ch == '>') {
                if (top < 0) {
                    errcol = col;
                    break;
                }
                char expected = 0;
                if (stack[top] == '(') expected = ')';
                else if (stack[top] == '[') expected = ']';
                else if (stack[top] == '{') expected = '}';
                else if (stack[top] == '<') expected = '>';
                if (ch != expected) {
                    errcol = col;
                    break;
                }
                top--;
            }
        }

        if (errcol == 0 && top >= 0) {
            errcol = colstack[top];
        }

        if (errcol != 0) {
            printf("ERR %d\n", errcol);
        } else {
            printf("OK %d\n", maxdepth);
        }
    }
    return 0;
}
