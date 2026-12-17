#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef __int128_t int128;

typedef enum {
    OP_PUSH, OP_ADD, OP_SUB, OP_MUL, OP_DIV, OP_MOD,
    OP_LT, OP_EQ, OP_DUP, OP_SWAP, OP_OVER, OP_DROP,
    OP_PRINT, OP_JMP, OP_JZ, OP_CALL, OP_RET, OP_HALT
} Opcode;

typedef struct {
    Opcode op;
    int128 val;
    char label_name[64];
    int target_pc;
} Instruction;

typedef struct {
    char name[64];
    int pc;
} Label;

Instruction prog[10005];
Label labels[1005];
int p_size = 0, l_size = 0;

void trim(char *s) {
    char *p = s;
    while (*p && isspace(*p)) p++;
    if (*p == '\0') { *s = '\0'; return; }
    char *end = p + strlen(p) - 1;
    while (end > p && isspace(*end)) end--;
    *(end + 1) = '\0';
    memmove(s, p, (end - p) + 2);
}

int main() {
    char buf[1024];
    while (fgets(buf, sizeof(buf), stdin)) {
        char *p = buf;
        while (*p && isspace(*p)) p++;
        if (*p == '\0' || *p == '#') continue;
        char *c = strchr(p, '#'); if (c) *c = '\0';
        trim(p);
        if (p[strlen(p)-1] == ':') {
            p[strlen(p)-1] = '\0';
            for (int i=0; i<l_size; i++) if (!strcmp(labels[i].name, p)) { printf("ERR duplicate label\n"); return 0; }
            strcpy(labels[l_size].name, p);
            labels[l_size++].pc = p_size;
        } else {
            char op[32];
            if (sscanf(p, "%31s", op) != 1) continue;
            Instruction inst = {0};
            if (!strcmp(op, "push")) {
                inst.op = OP_PUSH;
                char *arg = p + strlen(op);
                while (*arg && isspace(*arg)) arg++;
                if (*arg == '\0') { printf("ERR bad instruction\n"); return 0; }
                char *end;
                inst.val = strtoll(arg, &end, 10);
                while (*end && isspace(*end)) end++;
                if (*end != '\0') { printf("ERR bad instruction\n"); return 0; }
            } else if (!strcmp(op, "add")) inst.op = OP_ADD;
            else if (!strcmp(op, "sub")) inst.op = OP_SUB;
            else if (!strcmp(op, "mul")) inst.op = OP_MUL;
            else if (!strcmp(op, "div")) inst.op = OP_DIV;
            else if (!strcmp(op, "mod")) inst.op = OP_MOD;
            else if (!strcmp(op, "lt")) inst.op = OP_LT;
            else if (!strcmp(op, "eq")) inst.op = OP_EQ;
            else if (!strcmp(op, "dup")) inst.op = OP_DUP;
            else if (!strcmp(op, "swap")) inst.op = OP_SWAP;
            else if (!strcmp(op, "over")) inst.op = OP_OVER;
            else if (!strcmp(op, "drop")) inst.op = OP_DROP;
            else if (!strcmp(op, "print")) inst.op = OP_PRINT;
            else if (!strcmp(op, "jmp")) {
                inst.op = OP_JMP;
                if (sscanf(p + strlen(op), "%63s", inst.label_name) != 1) { printf("ERR bad instruction\n"); return 0; }
            } else if (!strcmp(op, "jz")) {
                inst.op = OP_JZ;
                if (sscanf(p + strlen(op), "%63s", inst.label_name) != 1) { printf("ERR bad instruction\n"); return 0; }
            } else if (!strcmp(op, "call")) {
                inst.op = OP_CALL;
                if (sscanf(p + strlen(op), "%63s", inst.label_name) != 1) { printf("ERR bad instruction\n"); return 0; }
            } else if (!strcmp(op, "ret")) inst.op = OP_RET;
            else if (!strcmp(op, "halt")) inst.op = OP_HALT;
            else { printf("ERR bad instruction\n"); return 0; }
            prog[p_size++] = inst;
        }
    }

    for (int i=0; i<p_size; i++) {
        if (prog[i].op == OP_JMP || prog[i].op == OP_JZ || prog[i].op == OP_CALL) {
            int found = -1;
            for (int j=0; j<l_size; j++) if (!strcmp(labels[j].name, prog[i].label_name)) { found = labels[j].pc; break; }
            if (found == -1) { printf("ERR unknown label\n"); return 0; }
            prog[i].target_pc = found;
        }
    }

    int128 stack[10000];
    int sp = 0;
    int call_stack[1001];
    int csp = 0;
    int pc = 0, steps = 0;

    while (pc < p_size) {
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
            int128 v = stack[--sp];
            char s[128];
            int pos = 0;
            if (v == 0) s[pos++] = '0';
            else {
                int neg = 0; if (v < 0) { neg = 1; v = -v; }
                char tmp[128]; int tpos = 0;
                while (v) { tmp[tpos++] = (v % 10) + '0'; v /= 10; }
                if (neg) s[pos++] = '-';
                while (tpos--) s[pos++] = tmp[tpos];
            }
            s[pos] = '\0'; printf("%s\n", s);
        } else if (inst->op == OP_JMP) pc = inst->target_pc, steps--; // avoid double counting
        else if (inst->op == OP_JZ) {
            if (sp < 1) { printf("ERR stack underflow\n"); return 0; }
            if (stack[--sp] == 0) { pc = inst->target_pc; steps--; }
        } else if (inst->op == OP_CALL) {
            if (csp >= 1000) { printf("ERR call depth\n"); return 0; }
            call_stack[csp++] = pc + 1;
            pc = inst->target_pc; steps--;
        } else if (inst->op == OP_RET) {
            if (csp == 0) { printf("ERR return without call\n"); return 0; }
            pc = call_stack[--csp]; steps--;
        } else if (inst->op == OP_HALT) break;
        pc++;
    }
    return 0;
}
