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
    int bad_push;       /* flag for invalid push operand */
    int missing_operand;/* flag for missing operand in jmp/jz/call */
    int extra_operand;  /* flag for extra operands */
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
        if (!tok) continue; 

        opcode_t op = OP_HALT; /* dummy init */
        int has_label = 0;
        int is_push = 0;
        char operand[256] = "";
        
        /* Initialize instruction fields */
        memset(&instrs[ninstr], 0, sizeof(instr_t));
        mpz_init(instrs[ninstr].val);
        instrs[ninstr].bad_push = 0;
        instrs[ninstr].missing_operand = 0;
        instrs[ninstr].extra_operand = 0;

        if (strcmp(tok, "push") == 0) {
            op = OP_PUSH;
            is_push = 1;
            tok = strtok(NULL, " \t");
            if (!tok) {
                instrs[ninstr].op = OP_PUSH;
                instrs[ninstr].bad_push = 1; /* Missing operand counts as bad? 
                                               Task says "wrong operand count" -> ERR bad instruction.
                                               So we mark it bad here or handle in validation. 
                                               Let's set op to PUSH but flag error later. */
                strcpy(operand, "");
            } else {
                strcpy(operand, tok);
                /* Check for extra tokens */
                if (strtok(NULL, " \t")) {
                    instrs[ninstr].extra_operand = 1;
                }
            }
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
        else if (strcmp(tok, "jmp") == 0) { op = OP_JMP; has_label = 1; }
        else if (strcmp(tok, "jz") == 0) { op = OP_JZ; has_label = 1; }
        else if (strcmp(tok, "call") == 0) { op = OP_CALL; has_label = 1; }
        else if (strcmp(tok, "ret") == 0) { op = OP_RET; }
        else if (strcmp(tok, "halt") == 0) { op = OP_HALT; }
        else {
            op = (opcode_t)-1; /* Unknown opcode */
            /* Consume remaining tokens to avoid confusion? Not strictly necessary if we just fail. */
            instrs[ninstr].op = op;
            ninstr++;
            continue;
        }

        if (has_label) {
            tok = strtok(NULL, " \t");
            if (!tok) {
                instrs[ninstr].missing_operand = 1;
            } else {
                strcpy(instrs[ninstr].label, tok);
                if (strtok(NULL, " \t")) {
                    instrs[ninstr].extra_operand = 1;
                }
            }
            instrs[ninstr].op = op;
        } else if (is_push) {
            instrs[ninstr].op = OP_PUSH;
            if (!operand[0]) {
                 instrs[ninstr].bad_push = 1;
            } else {
                 if (!parse_int(operand, instrs[ninstr].val)) {
                     instrs[ninstr].bad_push = 1;
                 }
            }
        } else {
            /* Instructions with no operands */
            /* Check for stray tokens */
            if (strtok(NULL, " \t")) {
                instrs[ninstr].extra_operand = 1;
            }
            instrs[ninstr].op = op;
        }
        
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
        
        /* Check for unknown opcode */
        if ((int)ins->op == -1) {
             printf("ERR bad instruction\n");
             return 0;
        }

        /* Check for structural errors flagged during parsing */
        if (ins->bad_push || ins->missing_operand || ins->extra_operand) {
            printf("ERR bad instruction\n");
            return 0;
        }

        if (ins->op == OP_JMP || ins->op == OP_JZ || ins->op == OP_CALL) {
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
                if (sp >= STACK_CAP) { 
                    /* Stack overflow not explicitly defined as error in prompt, 
                       but underflow is. Assuming large enough stack. */
                }
                mpz_set(stack[sp++], ins->val);
                pc++;
                break;
            case OP_ADD:
                if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
                /* pop b, a; push a+b */
                /* b is at sp-1, a is at sp-2 */
                mpz_add(stack[sp-2], stack[sp-2], stack[sp-1]);
                sp--;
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
                /* quotient truncated toward zero */
                mpz_tdiv_q(stack[sp-2], stack[sp-2], stack[sp-1]);
                sp--;
                pc++;
                break;
            case OP_MOD:
                if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
                if (mpz_sgn(stack[sp-1]) == 0) { printf("ERR division by zero\n"); return 0; }
                /* remainder with sign of a */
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
                if (sp >= STACK_CAP) { }
                mpz_set(stack[sp], stack[sp-1]);
                sp++;
                pc++;
                break;
            case OP_SWAP:
                if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
                {
                    mpz_t tmp; 
                    mpz_init(tmp);
                    mpz_swap(stack[sp-1], stack[sp-2]);
                    mpz_clear(tmp);
                }
                pc++;
                break;
            case OP_OVER:
                if (sp < 2) { printf("ERR stack underflow\n"); return 0; }
                if (sp >= STACK_CAP) { }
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
