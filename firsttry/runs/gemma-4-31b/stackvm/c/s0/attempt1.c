#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef __int128_t int128;

typedef enum {
    OP_PUSH, OP_ADD, OP_SUB, OP_MUL, OP_DIV, OP_MOD,
    OP_LT, OP_EQ, OP_DUP, OP_SWAP, OP_OVER, OP_DROP,
    OP_PRINT, OP_JMP, OP_JZ, OP_CALL, OP_RET, OP_HALT
} OpCode;

typedef struct {
    OpCode op;
    int128 val;
    char label_name[256];
    int target_idx;
} Instruction;

typedef struct {
    char name[256];
    int idx;
} Label;

int128 parse_i128(char *s) {
    int128 res = 0;
    int sign = 1, start = 0;
    if (*s == '-') { sign = -1; start = 1; }
    if (!isdigit(s[start])) return -2e30;
    while (s[start]) {
        if (!isdigit(s[start])) return -2e30;
        res = res * 10 + (s[start] - '0');
        start++;
    }
    return res * sign;
}

void print_i128(int128 n) {
    if (n == 0) { printf("0\n"); return; }
    if (n < 0) { printf("-"); n = -n; }
    char buf[64];
    int i = 0;
    while (n > 0) {
        buf[i++] = (char)((n % 10) + '0');
        n /= 10;
    }
    while (i--) putchar(buf[i]);
    putchar('\n');
}

int main() {
    char line[1024];
    Instruction *prog = NULL;
    int prog_size = 0, prog_cap = 0;
    Label *labels = NULL;
    int label_count = 0, label_cap = 0;

    while (fgets(line, sizeof(line), stdin)) {
        char *p = line;
        while (*p && isspace(*p)) p++;
        if (*p == '\0' || *p == '#') continue;
        char *comment = strchr(p, '#');
        if (comment) *comment = '\0';
        char *end = p + strlen(p) - 1;
        while (end > p && isspace(*end)) *end-- = '\0';

        if (strchr(p, ':') && !strchr(p, ' ')) {
            char *colon = strchr(p, ':');
            *colon = '\0';
            if (label_count >= label_cap) {
                label_cap = label_cap ? label_cap * 2 : 16;
                labels = realloc(labels, label_cap * sizeof(Label));
            }
            strcpy(labels[label_count].name, p);
            labels[label_count].idx = prog_size;
            label_count++;
            continue;
        }

        if (prog_size >= prog_cap) {
            prog_cap = prog_cap ? prog_cap * 2 : 16;
            prog = realloc(prog, prog_cap * sizeof(Instruction));
        }

        char op_name[64];
        if (sscanf(p, "%63s", op_name) != 1) { printf("ERR bad instruction\n"); return 0; }
        Instruction *inst = &prog[prog_size++];
        char arg1[256];
        int has_arg = sscanf(p + strlen(op_name), "%255s", arg1) == 1;

        if (strcmp(op_name, "push") == 0) {
            if (!has_arg) { printf("ERR bad instruction\n"); return 0; }
            inst->op = OP_PUSH; inst->val = parse_i128(arg1);
            if (inst->val == -2e30) { printf("ERR bad instruction\n"); return 0; }
        } else if (strcmp(op_name, "add") == 0) inst->op = OP_ADD;
        else if (strcmp(op_name, "sub") == 0) inst->op = OP_SUB;
        else if (strcmp(op_name, "mul") == 0) inst->op = OP_MUL;
        else if (strcmp(op_name, "div") == 0) inst->op = OP_DIV;
        else if (strcmp(op_name, "mod") == 0) inst->op = OP_MOD;
        else if (strcmp(op_name, "lt") == 0) inst->op = OP_LT;
        else if (strcmp(op_name, "eq") == 0) inst->op = OP_EQ;
        else if (strcmp(op_name, "dup") == 0) inst->op = OP_DUP;
        else if (strcmp(op_name, "swap") == 0) inst->op = OP_SWAP;
        else if (strcmp(op_name, "over") == 0) inst->op = OP_OVER;
        else if (strcmp(op_name, "drop") == 0) inst->op = OP_DROP;
        else if (strcmp(op_name, "print") == 0) inst->op = OP_PRINT;
        else if (strcmp(op_name, "jmp") == 0) {
            if (!has_arg) { printf("ERR bad instruction\n"); return 0; }
            inst->op = OP_JMP; strcpy(inst->label_name, arg1);
        } else if (strcmp(op_name, "jz") == 0) {
            if (!has_arg) { printf("ERR bad instruction\n"); return 0; }
            inst->op = OP_JZ; strcpy(inst->label_name, arg1);
        } else if (strcmp(op_name, "call") == 0) {
            if (!has_arg) { printf("ERR bad instruction\n"); return 0; }
            inst->op = OP_CALL; strcpy(inst->label_name, arg1);
        } else if (strcmp(op_name, "ret") == 0) inst->op = OP_RET;
        else if (strcmp(op_name, "halt") == 0) inst->op = OP_HALT;
        else { printf("ERR bad instruction\n"); return 0; }
    }

    for (int i = 0; i < label_count; i++) {
        for (int j = i + 1; j < label_count; j++) {
            if (strcmp(labels[i].name, labels[j].name) == 0) { printf("ERR duplicate label\n"); return 0; }
        }
    }

    for (int i = 0; i < prog_size; i++) {
        if (prog[i].op == OP_JMP || prog[i].op == OP_JZ || prog[i].op == OP_CALL) {
            int found = 0;
            for (int j = 0; j < label_count; j++) {
                if (strcmp(prog[i].label_name, labels[j].name) == 0) {
                    prog[i].target_idx = labels[j].idx;
                    found = 1; break;
                }
            }
            if (!found) { printf("ERR unknown label\n"); return 0; }
        }
    }

    int128 stack[100000]; int sp = 0;
    int call_stack[1001]; int csp = 0;
    int pc = 0, steps = 0;

    while (pc < prog_size) {
        if (steps >= 100000) { printf("ERR step limit\n"); return 0; }
        steps++;
        Instruction *inst = &prog[pc];
        if (inst->op == OP_PUSH) stack[sp++] = inst->val;
        else if (inst->op == OP_ADD) {
            if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
            int128 b = stack[--sp], a = stack[--sp]; stack[sp++] = a + b;
        } else if (inst->op == OP_SUB) {
            if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
            int128 b = stack[--sp], a = stack[--sp]; stack[sp++] = a - b;
        } else if (inst->op == OP_MUL) {
            if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
            int128 b = stack[--sp], a = stack[--sp]; stack[sp++] = a * b;
        } else if (inst->op == OP_DIV) {
            if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
            int128 b = stack[--sp], a = stack[--sp];
            if (b == 0) { printf("ERR division by zero\n"); return 0; }
            stack[sp++] = a / b;
        } else if (inst->op == OP_MOD) {
            if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
            int128 b = stack[--sp], a = stack[--sp];
            if (b == 0) { printf("ERR division by zero\n"); return 0; }
            stack[sp++] = a % b;
        } else if (inst->op == OP_LT) {
            if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
            int128 b = stack[--sp], a = stack[--sp]; stack[sp++] = (a < b);
        } else if (inst->op == OP_EQ) {
            if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
            int128 b = stack[--sp], a = stack[--sp]; stack[sp++] = (a == b);
        } else if (inst->op == OP_DUP) {
            if (sp < 1) { printf("ERR stack underflow\n"); return 0; }
            stack[sp] = stack[sp-1]; sp++;
        } else if (inst->op == OP_SWAP) {
            if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
            int128 tmp = stack[sp-1]; stack[sp-1] = stack[sp-2]; stack[sp-2] = tmp;
        } else if (inst->op == OP_OVER) {
            if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
            stack[sp] = stack[sp-2]; sp++;
        } else if (inst->op == OP_DROP) {
            if (sp < 1) { printf("ERR stack underflow\n"); return 0; }
            sp--;
        } else if (inst->op == OP_PRINT) {
            if (sp < 1) { printf("ERR stack underflow\n"); return 0; }
            print_i128(stack[--sp]);
        } else if (inst->op == OP_JMP) {
            pc = inst->target_idx; continue;
        } else if (inst->op == OP_JZ) {
            if (sp < 1) { printf("ERR stack underflow\n"); return 0; }
            if (stack[--sp] == 0) { pc = inst->target_idx; continue; }
        } else if (inst->op == OP_CALL) {
            if (csp >= 1000) { printf("ERR call depth\n"); return 0; }
            call_stack[csp++] = pc + 1;
            pc = inst->target_idx; continue;
        } else if (inst->op == OP_RET) {
            if (csp == 0) { printf("ERR return without call\n"); return 0; }
            pc = call_stack[--csp]; continue;
        } else if (inst->op == OP_HALT) {
            break;
        }
        pc++;
    }
    return 0;
}
