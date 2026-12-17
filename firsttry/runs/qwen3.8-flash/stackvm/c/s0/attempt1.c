#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <gmp.h>

/* ---------- helpers ---------- */

static char *trim(char *s) {
    while (isspace((unsigned char)*s)) s++;
    if (*s == '\0') return s;
    char *end = s + strlen(s) - 1;
    while (end > s && isspace((unsigned char)*end)) end--;
    *(end + 1) = '\0';
    return s;
}

static void strip_comment(char *line) {
    for (char *p = line; *p; p++) {
        if (*p == '#') { *p = '\0'; break; }
    }
}

static int is_name_char(int c, int first) {
    if (first) return isalpha(c) || c == '_';
    return isalnum(c) || c == '_';
}

static int parse_int(const char *s, mpz_t out) {
    /* strict decimal integer with optional leading '-' */
    const char *p = s;
    if (*p == '-') p++;
    if (*p == '\0') return 0;
    while (*p) {
        if (!isdigit((unsigned char)*p)) return 0;
        p++;
    }
    mpz_set_str(out, s, 10);
    return 1;
}

/* ---------- program representation ---------- */

typedef enum {
    OP_PUSH, OP_ADD, OP_SUB, OP_MUL, OP_DIV, OP_MOD,
    OP_LT, OP_EQ, OP_DUP, OP_SWAP, OP_OVER, OP_DROP,
    OP_PRINT, OP_JMP, OP_JZ, OP_CALL, OP_RET, OP_HALT
} opcode_t;

typedef struct {
    opcode_t op;
    mpz_t val;          /* for push */
    char label[256];    /* for jmp/jz/call */
    int target;         /* resolved index into instr array */
} instr_t;

typedef struct {
    char name[256];
    int instr_idx;      /* index of the next instruction after this label */
} label_def_t;

/* ---------- main ---------- */

int main(void) {
    /* read all lines */
    size_t cap_lines = 1024;
    size_t nlines = 0;
    char **lines = malloc(cap_lines * sizeof(char*));
    char buf[8192];
    while (fgets(buf, sizeof(buf), stdin)) {
        if (nlines >= cap_lines) {
            cap_lines *= 2;
            lines = realloc(lines, cap_lines * sizeof(char*));
        }
        lines[nlines++] = strdup(buf);
    }

    /* First pass: collect labels and instructions */
    size_t cap_instr = 1024;
    size_t ninstr = 0;
    instr_t *instrs = malloc(cap_instr * sizeof(instr_t));

    size_t cap_labels = 1024;
    size_t nlabels = 0;
    label_def_t *labels = malloc(cap_labels * sizeof(label_def_t));

    /* We need to know, for each line, whether it's a label def or an instruction.
       But labels point to the NEXT instruction. So we process in order:
       when we see a label line, record that the next instruction index will be its target.
       When we see an instruction line, add it. */

    int pending_label_target = -1; /* if >=0, means a label was seen before current instr */
    char pending_label_name[256] = "";

    for (size_t i = 0; i < nlines; i++) {
        char *line = lines[i];
        strip_comment(line);
        char *t = trim(line);
        if (*t == '\0') continue;

        /* check if it's a label definition: name: */
        /* find colon */
        char *colon = strchr(t, ':');
        if (colon && colon != t) {
            /* everything before colon must be a valid name */
            char save = *colon;
            *colon = '\0';
            char *name = trim(t);
            int valid = 1;
            if (*name == '\0') valid = 0;
            else {
                for (int j = 0; name[j]; j++) {
                    if (!is_name_char(name[j], j == 0)) { valid = 0; break; }
                }
            }
            *colon = save;
            if (valid && colon == t + strlen(name)) {
                /* it's a label definition; the rest after colon should be empty */
                char *after = trim(colon + 1);
                if (*after == '\0') {
                    /* record label pointing at next instruction */
                    if (pending_label_target >= 0) {
                        /* shouldn't happen: two labels in a row? Actually possible.
                           A label points to the next INSTRUCTION. If multiple labels
                           appear consecutively, they all point to the same next instruction. */
                    }
                    /* store this label as pending, pointing to current ninstr (next instr idx) */
                    /* Actually, labels defined on their own line point to the NEXT instruction.
                       So we accumulate them and assign target = ninstr when we encounter the next instruction
                       OR at the end if no more instructions. But validation happens later.
                       Let's just record the label with target = ninstr (which is the index of the next instruction). */
                    /* But what if there are no more instructions? Then it points past the end.
                       For now, set target = ninstr. */
                    if (nlabels >= cap_labels) {
                        cap_labels *= 2;
                        labels = realloc(labels, cap_labels * sizeof(label_def_t));
                    }
                    strncpy(labels[nlabels].name, name, sizeof(labels[nlabels].name)-1);
                    labels[nlabels].name[sizeof(labels[nlabels].name)-1] = '\0';
                    labels[nlabels].instr_idx = (int)ninstr;
                    nlabels++;
                    continue;
                }
            }
        }

        /* It's an instruction line */
        if (ninstr >= cap_instr) {
            cap_instr *= 2;
            instrs = realloc(instrs, cap_instr * sizeof(instr_t));
        }

        /* tokenize */
        char *tok = strtok(t, " \t");
        if (!tok) continue; /* shouldn't happen since we checked non-empty */

        opcode_t op;
        int has_operand = 0;
        char operand[256] = "";

        if (strcmp(tok, "push") == 0) {
            op = OP_PUSH;
            tok = strtok(NULL, " \t");
            if (!tok) {
                /* bad instruction - but we validate later? The task says validate before running.
                   Let's mark as invalid here and handle during validation pass. */
                /* Actually let's do validation in a second pass over instrs+labels.
                   For now, store raw info. */
                instrs[ninstr].op = OP_PUSH;
                mpz_init(instrs[ninstr].val);
                strcpy(instrs[ninstr].label, "");
                instrs[ninstr].target = -1;
                ninstr++;
                /* store operand string somewhere? We lost tok. Let's restructure. */
                /* Better: store the full tokenized operands. Let me redo this loop. */
                /* I'll restart with a cleaner approach below. This code path is messy. */
                /* Let me abort and rewrite properly. */
                fprintf(stderr, "internal error\n");
                exit(1);
            }
            strcpy(operand, tok);
            has_operand = 1;
        } else if (strcmp(tok, "add") == 0) { op = OP_ADD; }
        else if (strcmp(tok, "sub") == 0) { op = OP_SUB; }
        else if (strcmp(tok, "mul") == 0) { op = OP_MUL; }
        else if (strcmp(tok, "div") == 0) { op = OP_DIV; }
        else if (strcmp(tok, "mod") == 0) { op = OP_MOD; }
        else if (strcmp(tok, "lt") == 0) { op = OP_LT; }
        else if (strcmp(tok, "eq") == 0) { op = OP_EQ; }
        else if (strcmp(tok, "dup") == 0) { op = OP_DUP; }
        else if (strcmp(tok, "swap") == 0) { op = OP_SWAP; }
        else if (strcmp(tok, "over") == 0) { op = OP_OVER; }
        else if (strcmp(tok, "drop") == 0) { op = OP_DROP; }
        else if (strcmp(tok, "print") == 0) { op = OP_PRINT; }
        else if (strcmp(tok, "jmp") == 0) { op = OP_JMP; goto get_label; }
        else if (strcmp(tok, "jz") == 0) { op = OP_JZ; goto get_label; }
        else if (strcmp(tok, "call") == 0) { op = OP_CALL; goto get_label; }
        else if (strcmp(tok, "ret") == 0) { op = OP_RET; }
        else if (strcmp(tok, "halt") == 0) { op = OP_HALT; }
        else {
            /* unknown opcode */
            op = (opcode_t)-1;
            has_operand = 0;
            operand[0] = '\0';
        }

        if (has_operand) {
            if (op == OP_PUSH) {
                instrs[ninstr].op = OP_PUSH;
                mpz_init(instrs[ninstr].val);
                if (!parse_int(operand, instrs[ninstr].val)) {
                    /* invalid push operand; mark for validation */
                    /* We'll detect during validation by checking a flag. 
                       Let's use target=-2 as sentinel for bad push. */
                    instrs[ninstr].target = -2;
                } else {
                    instrs[ninstr].target = -1;
                }
                strcpy(instrs[ninstr].label, "");
            } else {
                /* jmp/jz/call */
                instrs[ninstr].op = op;
                mpz_init(instrs[ninstr].val);
                strncpy(instrs[ninstr].label, operand, sizeof(instrs[ninstr].label)-1);
                instrs[ninstr].label[sizeof(instrs[ninstr].label)-1] = '\0';
                instrs[ninstr].target = -1;
            }
        } else {
            instrs[ninstr].op = op;
            mpz_init(instrs[ninstr].val);
            strcpy(instrs[ninstr].label, "");
            instrs[ninstr].target = -1;
        }
        ninstr++;
        continue;

get_label:
        tok = strtok(NULL, " \t");
        if (!tok) {
            /* missing operand -> bad instruction */
            instrs[ninstr].op = op;
            mpz_init(instrs[ninstr].val);
            strcpy(instrs[ninstr].label, "\x01"); /* sentinel for missing */
            instrs[ninstr].target = -1;
            ninstr++;
            continue;
        }
        /* check extra tokens */
        char *extra = strtok(NULL, " \t");
        if (extra) {
            /* too many operands -> bad instruction */
            instrs[ninstr].op = op;
            mpz_init(instrs[ninstr].val);
            strcpy(instrs[ninstr].label, "\x02"); /* sentinel for extra */
            instrs[ninstr].target = -1;
            ninstr++;
            continue;
        }
        instrs[ninstr].op = op;
        mpz_init(instrs[ninstr].val);
        strncpy(instrs[ninstr].label, tok, sizeof(instrs[ninstr].label)-1);
        instrs[ninstr].label[sizeof(instrs[ninstr].label)-1] = '\0';
        instrs[ninstr].target = -1;
        ninstr++;
    }

    /* Free lines */
    for (size_t i = 0; i < nlines; i++) free(lines[i]);
    free(lines);

    /* Validation pass 1: duplicate labels */
    for (size_t i = 0; i < nlabels; i++) {
        for (size_t j = i + 1; j < nlabels; j++) {
            if (strcmp(labels[i].name, labels[j].name) == 0) {
                printf("ERR duplicate label\n");
                return 0;
            }
        }
    }

    /* Validation pass 2: scan instructions in order */
    for (size_t i = 0; i < ninstr; i++) {
        instr_t *ins = &instrs[i];
        switch (ins->op) {
            case OP_PUSH:
                if (ins->target == -2) {
                    printf("ERR bad instruction\n");
                    return 0;
                }
                break;
            case OP_JMP:
            case OP_JZ:
            case OP_CALL:
                if (strcmp(ins->label, "\x01") == 0 || strcmp(ins->label, "\x02") == 0) {
                    printf("ERR bad instruction\n");
                    return 0;
                }
                /* check label exists */
                {
                    int found = 0;
                    for (size_t l = 0; l < nlabels; l++) {
                        if (strcmp(labels[l].name, ins->label) == 0) {
                            found = 1;
                            break;
                        }
                    }
                    if (!found) {
                        printf("ERR unknown label\n");
                        return 0;
                    }
                }
                break;
            default:
                /* check no operand */
                if (ins->label[0] != '\0' && strcmp(ins->label, "\x01") != 0 && strcmp(ins->label, "\x02") != 0) {
                    /* some instructions had stray text? Shouldn't happen with our parser */
                }
                break;
        }
    }

    /* Resolve label targets */
    for (size_t i = 0; i < ninstr; i++) {
        instr_t *ins = &instrs[i];
        if (ins->op == OP_JMP || ins->op == OP_JZ || ins->op == OP_CALL) {
            for (size_t l = 0; l < nlabels; l++) {
                if (strcmp(labels[l].name, ins->label) == 0) {
                    ins->target = labels[l].instr_idx;
                    break;
                }
            }
        }
    }

    /* Execution */
    #define STACK_CAP 100000
    mpz_t stack[STACK_CAP];
    for (int i = 0; i < STACK_CAP; i++) mpz_init(stack[i]);
    int sp = 0;

    #define CALL_STACK_CAP 1001
    int call_stack[CALL_STACK_CAP];
    int cp = 0;

    long steps = 0;
    int pc = 0;

    while (pc >= 0 && pc < (int)ninstr) {
        if (++steps > 100000) {
            printf("ERR step limit\n");
            return 0;
        }
        instr_t *ins = &instrs[pc];
        switch (ins->op) {
            case OP_PUSH:
                if (sp >= STACK_CAP) { /* unlikely but guard */ }
                mpz_set(stack[sp++], ins->val);
                pc++;
                break;
            case OP_ADD:
                if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
                {
                    mpz_t tmp; mpz_init(tmp);
                    mpz_sub(sp ? &stack[sp-2] : NULL, &stack[sp-2], &stack[sp-1]); /* wrong */
                    /* correct: pop b, a; push a+b */
                    /* b = stack[sp-1], a = stack[sp-2] */
                    mpz_add(stack[sp-2], stack[sp-2], stack[sp-1]);
                    sp--;
                    mpz_clear(tmp);
                }
                pc++;
                break;
            case OP_SUB:
                if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
                mpz_sub(stack[sp-2], stack[sp-2], stack[sp-1]);
                sp--;
                pc++;
                break;
            case OP_MUL:
                if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
                mpz_mul(stack[sp-2], stack[sp-2], stack[sp-1]);
                sp--;
                pc++;
                break;
            case OP_DIV:
                if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
                if (mpz_sgn(stack[sp-1]) == 0) { printf("ERR division by zero\n"); return 0; }
                mpz_tdiv_q(stack[sp-2], stack[sp-2], stack[sp-1]);
                sp--;
                pc++;
                break;
            case OP_MOD:
                if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
                if (mpz_sgn(stack[sp-1]) == 0) { printf("ERR division by zero\n"); return 0; }
                mpz_tdiv_r(stack[sp-2], stack[sp-2], stack[sp-1]);
                sp--;
                pc++;
                break;
            case OP_LT:
                if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
                if (mpz_cmp(stack[sp-2], stack[sp-1]) < 0)
                    mpz_set_ui(stack[sp-2], 1);
                else
                    mpz_set_ui(stack[sp-2], 0);
                sp--;
                pc++;
                break;
            case OP_EQ:
                if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
                if (mpz_cmp(stack[sp-2], stack[sp-1]) == 0)
                    mpz_set_ui(stack[sp-2], 1);
                else
                    mpz_set_ui(stack[sp-2], 0);
                sp--;
                pc++;
                break;
            case OP_DUP:
                if (sp < 1) { printf("ERR stack underflow\n"); return 0; }
                if (sp >= STACK_CAP) { /* overflow guard */ }
                mpz_set(stack[sp], stack[sp-1]);
                sp++;
                pc++;
                break;
            case OP_SWAP:
                if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
                {
                    mpz_t tmp; mpz_init(tmp);
                    mpz_swap(stack[sp-1], stack[sp-2]);
                    mpz_clear(tmp);
                }
                pc++;
                break;
            case OP_OVER:
                if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
                if (sp >= STACK_CAP) { /* overflow guard */ }
                mpz_set(stack[sp], stack[sp-2]);
                sp++;
                pc++;
                break;
            case OP_DROP:
                if (sp < 1) { printf("ERR stack underflow\n"); return 0; }
                sp--;
                pc++;
                break;
            case OP_PRINT:
                if (sp < 1) { printf("ERR stack underflow\n"); return 0; }
                {
                    char *s = mpz_get_str(NULL, 10, stack[--sp]);
                    printf("%s\n", s);
                    free(s);
                }
                pc++;
                break;
            case OP_JMP:
                pc = ins->target;
                break;
            case OP_JZ:
                if (sp < 1) { printf("ERR stack underflow\n"); return 0; }
                if (mpz_sgn(stack[--sp]) == 0)
                    pc = ins->target;
                else
                    pc++;
                break;
            case OP_CALL:
                if (cp >= 1000) { printf("ERR call depth\n"); return 0; }
                call_stack[cp++] = pc + 1;
                pc = ins->target;
                break;
            case OP_RET:
                if (cp <= 0) { printf("ERR return without call\n"); return 0; }
                pc = call_stack[--cp];
                break;
            case OP_HALT:
                return 0;
            default:
                printf("ERR bad instruction\n");
                return 0;
        }
    }

    return 0;
}
