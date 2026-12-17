#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>
#include <stdint.h>
#include <errno.h>

#define MAX_LABELS 1000
#define MAX_CALL_DEPTH 1000
#define MAX_STEPS 100000

typedef struct {
    char *name;
    int index;
} Label;

typedef enum {
    OP_PUSH,
    OP_ADD,
    OP_SUB,
    OP_MUL,
    OP_DIV,
    OP_MOD,
    OP_LT,
    OP_EQ,
    OP_DUP,
    OP_SWAP,
    OP_OVER,
    OP_DROP,
    OP_PRINT,
    OP_JMP,
    OP_JZ,
    OP_CALL,
    OP_RET,
    OP_HALT,
    OP_INVALID
} Opcode;

typedef struct {
    Opcode opcode;
    char *operand; // for push, label names for others
} Instruction;

Label labels[MAX_LABELS];
int label_count = 0;

Instruction program[100000];
int program_size = 0;

long long stack[100000];
int stack_size = 0;

int call_stack[MAX_CALL_DEPTH];
int call_stack_size = 0;

int pc = 0;
int step_count = 0;

void push_int(long long val) {
    if (stack_size >= 100000) {
        fprintf(stderr, "ERR stack underflow\n");
        exit(0);
    }
    stack[stack_size++] = val;
}

long long pop_int() {
    if (stack_size <= 0) {
        fprintf(stderr, "ERR stack underflow\n");
        exit(0);
    }
    return stack[--stack_size];
}

void push_call(int addr) {
    if (call_stack_size >= MAX_CALL_DEPTH) {
        fprintf(stderr, "ERR call depth\n");
        exit(0);
    }
    call_stack[call_stack_size++] = addr;
}

int pop_call() {
    if (call_stack_size <= 0) {
        fprintf(stderr, "ERR return without call\n");
        exit(0);
    }
    return call_stack[--call_stack_size];
}

bool is_label_char(char c) {
    return isalpha(c) || c == '_' || isdigit(c);
}

bool is_integer(const char *s) {
    if (*s == '\0') return false;
    if (*s == '-') s++;
    if (*s == '\0') return false;
    while (*s) {
        if (!isdigit(*s)) return false;
        s++;
    }
    return true;
}

int find_label(const char *name) {
    for (int i = 0; i < label_count; i++) {
        if (strcmp(labels[i].name, name) == 0) {
            return labels[i].index;
        }
    }
    return -1;
}

void add_label(const char *name, int index) {
    for (int i = 0; i < label_count; i++) {
        if (strcmp(labels[i].name, name) == 0) {
            fprintf(stderr, "ERR duplicate label\n");
            exit(0);
        }
    }
    if (label_count >= MAX_LABELS) {
        fprintf(stderr, "ERR duplicate label\n");
        exit(0);
    }
    labels[label_count].name = strdup(name);
    labels[label_count].index = index;
    label_count++;
}

Opcode parse_opcode(const char *op) {
    if (strcmp(op, "push") == 0) return OP_PUSH;
    if (strcmp(op, "add") == 0) return OP_ADD;
    if (strcmp(op, "sub") == 0) return OP_SUB;
    if (strcmp(op, "mul") == 0) return OP_MUL;
    if (strcmp(op, "div") == 0) return OP_DIV;
    if (strcmp(op, "mod") == 0) return OP_MOD;
    if (strcmp(op, "lt") == 0) return OP_LT;
    if (strcmp(op, "eq") == 0) return OP_EQ;
    if (strcmp(op, "dup") == 0) return OP_DUP;
    if (strcmp(op, "swap") == 0) return OP_SWAP;
    if (strcmp(op, "over") == 0) return OP_OVER;
    if (strcmp(op, "drop") == 0) return OP_DROP;
    if (strcmp(op, "print") == 0) return OP_PRINT;
    if (strcmp(op, "jmp") == 0) return OP_JMP;
    if (strcmp(op, "jz") == 0) return OP_JZ;
    if (strcmp(op, "call") == 0) return OP_CALL;
    if (strcmp(op, "ret") == 0) return OP_RET;
    if (strcmp(op, "halt") == 0) return OP_HALT;
    return OP_INVALID;
}

void parse_program() {
    char *line = NULL;
    size_t len = 0;
    ssize_t read;
    int line_num = 0;

    while ((read = getline(&line, &len, stdin)) != -1) {
        line_num++;

        // Remove comment
        char *comment = strchr(line, '#');
        if (comment) *comment = '\0';

        // Strip whitespace
        char *start = line;
        while (isspace((unsigned char)*start)) start++;
        char *end = start + strlen(start) - 1;
        while (end >= start && isspace((unsigned char)*end)) end--;
        end[1] = '\0';

        if (*start == '\0') continue; // Empty line

        // Check for label
        char *colon = strchr(start, ':');
        if (colon) {
            *colon = '\0';
            char *label_name = start;
            while (*label_name && isspace((unsigned char)*label_name)) label_name++;
            char *label_end = label_name + strlen(label_name) - 1;
            while (label_end >= label_name && isspace((unsigned char)*label_end)) label_end--;
            label_end[1] = '\0';

            if (strlen(label_name) == 0) {
                fprintf(stderr, "ERR bad instruction\n");
                exit(0);
            }

            for (char *p = label_name; *p; p++) {
                if (p == label_name) {
                    if (!isalpha((unsigned char)*p) && *p != '_') {
                        fprintf(stderr, "ERR bad instruction\n");
                        exit(0);
                    }
                } else {
                    if (!is_label_char(*p)) {
                        fprintf(stderr, "ERR bad instruction\n");
                        exit(0);
                    }
                }
            }

            add_label(label_name, program_size);
            continue;
        }

        // Parse instruction
        char *op = start;
        char *space = strchr(op, ' ');
        char *operand = NULL;

        if (space) {
            *space = '\0';
            operand = space + 1;
            while (isspace((unsigned char)*operand)) operand++;
        }

        Opcode opcode = parse_opcode(op);
        if (opcode == OP_INVALID) {
            fprintf(stderr, "ERR bad instruction\n");
            exit(0);
        }

        program[program_size].opcode = opcode;
        program[program_size].operand = NULL;

        switch (opcode) {
            case OP_PUSH:
                if (!operand || *operand == '\0') {
                    fprintf(stderr, "ERR bad instruction\n");
                    exit(0);
                }
                if (!is_integer(operand)) {
                    fprintf(stderr, "ERR bad instruction\n");
                    exit(0);
                }
                program[program_size].operand = strdup(operand);
                break;

            case OP_JMP:
            case OP_JZ:
            case OP_CALL:
                if (!operand || *operand == '\0') {
                    fprintf(stderr, "ERR bad instruction\n");
                    exit(0);
                }
                program[program_size].operand = strdup(operand);
                break;

            default:
                if (operand && *operand != '\0') {
                    fprintf(stderr, "ERR bad instruction\n");
                    exit(0);
                }
                break;
        }

        program_size++;
    }

    free(line);

    // Validate labels and unknown labels
    for (int i = 0; i < program_size; i++) {
        if (program[i].opcode == OP_PUSH) {
            // Already validated
        } else if (program[i].opcode == OP_JMP || program[i].opcode == OP_JZ || program[i].opcode == OP_CALL) {
            if (find_label(program[i].operand) == -1) {
                fprintf(stderr, "ERR unknown label\n");
                exit(0);
            }
        }
    }
}

void execute() {
    while (pc < program_size) {
        if (step_count++ >= MAX_STEPS) {
            fprintf(stderr, "ERR step limit\n");
            exit(0);
        }

        Instruction *instr = &program[pc];
        long long a, b;

        switch (instr->opcode) {
            case OP_PUSH:
                push_int(atoll(instr->operand));
                pc++;
                break;

            case OP_ADD:
                b = pop_int();
                a = pop_int();
                push_int(a + b);
                pc++;
                break;

            case OP_SUB:
                b = pop_int();
                a = pop_int();
                push_int(a - b);
                pc++;
                break;

            case OP_MUL:
                b = pop_int();
                a = pop_int();
                push_int(a * b);
                pc++;
                break;

            case OP_DIV:
                b = pop_int();
                a = pop_int();
                if (b == 0) {
                    fprintf(stderr, "ERR division by zero\n");
                    exit(0);
                }
                push_int(a / b);
                pc++;
                break;

            case OP_MOD:
                b = pop_int();
                a = pop_int();
                if (b == 0) {
                    fprintf(stderr, "ERR division by zero\n");
                    exit(0);
                }
                push_int(a % b);
                pc++;
                break;

            case OP_LT:
                b = pop_int();
                a = pop_int();
                push_int(a < b ? 1 : 0);
                pc++;
                break;

            case OP_EQ:
                b = pop_int();
                a = pop_int();
                push_int(a == b ? 1 : 0);
                pc++;
                break;

            case OP_DUP:
                a = pop_int();
                push_int(a);
                push_int(a);
                pc++;
                break;

            case OP_SWAP:
                b = pop_int();
                a = pop_int();
                push_int(b);
                push_int(a);
                pc++;
                break;

            case OP_OVER:
                b = pop_int();
                a = pop_int();
                push_int(a);
                push_int(b);
                push_int(a);
                pc++;
                break;

            case OP_DROP:
                pop_int();
                pc++;
                break;

            case OP_PRINT:
                printf("%lld\n", pop_int());
                fflush(stdout);
                pc++;
                break;

            case OP_JMP: {
                int target = find_label(instr->operand);
                pc = target;
                break;
            }

            case OP_JZ: {
                a = pop_int();
                if (a == 0) {
                    int target = find_label(instr->operand);
                    pc = target;
                } else {
                    pc++;
                }
                break;
            }

            case OP_CALL: {
                int target = find_label(instr->operand);
                push_call(pc + 1);
                pc = target;
                break;
            }

            case OP_RET: {
                int target = pop_call();
                pc = target;
                break;
            }

            case OP_HALT:
                return;

            default:
                fprintf(stderr, "ERR bad instruction\n");
                exit(0);
        }
    }
}

int main() {
    parse_program();
    execute();
    return 0;
}
