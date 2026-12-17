#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdint.h>
#include <errno.h>
#include <stdbool.h>

#define MAX_LABELS 10000
#define MAX_INSTRUCTIONS 100000
#define CALL_STACK_SIZE 1000
#define STEP_LIMIT 100000

typedef struct {
    char *name;
    int target;
} Label;

typedef struct {
    char *opcode;
    char *operand;
} Instruction;

static Label labels[MAX_LABELS];
static int label_count = 0;
static Instruction program[MAX_INSTRUCTIONS];
static int program_size = 0;
static int *stack = NULL;
static int stack_size = 0;
static int stack_capacity = 0;
static int *call_stack = NULL;
static int call_stack_size = 0;
static int pc = 0;
static int step_count = 0;
static bool halted = false;

static void error(const char *msg) {
    // Print output so far (stack output via print instructions)
    fflush(stdout);
    printf("ERR %s\n", msg);
    exit(0);
}

static void ensure_stack_space(int needed) {
    if (stack_size + needed > stack_capacity) {
        stack_capacity = stack_size + needed + 100;
        stack = realloc(stack, stack_capacity * sizeof(int));
        if (!stack) {
            fprintf(stderr, "Memory allocation failed\n");
            exit(1);
        }
    }
}

static void push(int value) {
    ensure_stack_space(1);
    stack[stack_size++] = value;
}

static int pop() {
    if (stack_size == 0) {
        error("stack underflow");
    }
    return stack[--stack_size];
}

static void add() {
    if (stack_size < 2) error("stack underflow");
    int b = pop();
    int a = pop();
    push(a + b);
}

static void sub() {
    if (stack_size < 2) error("stack underflow");
    int b = pop();
    int a = pop();
    push(a - b);
}

static void mul() {
    if (stack_size < 2) error("stack underflow");
    int b = pop();
    int a = pop();
    push(a * b);
}

static void div_op() {
    if (stack_size < 2) error("stack underflow");
    int b = pop();
    int a = pop();
    if (b == 0) error("division by zero");
    push(a / b);
}

static void mod() {
    if (stack_size < 2) error("stack underflow");
    int b = pop();
    int a = pop();
    if (b == 0) error("division by zero");
    push(a % b);
}

static void lt() {
    if (stack_size < 2) error("stack underflow");
    int b = pop();
    int a = pop();
    push(a < b ? 1 : 0);
}

static void eq() {
    if (stack_size < 2) error("stack underflow");
    int b = pop();
    int a = pop();
    push(a == b ? 1 : 0);
}

static void dup() {
    if (stack_size < 1) error("stack underflow");
    push(stack[stack_size - 1]);
}

static void swap() {
    if (stack_size < 2) error("stack underflow");
    int a = stack[stack_size - 2];
    int b = stack[stack_size - 1];
    stack[stack_size - 2] = b;
    stack[stack_size - 1] = a;
}

static void over() {
    if (stack_size < 2) error("stack underflow");
    push(stack[stack_size - 2]);
}

static void drop() {
    if (stack_size < 1) error("stack underflow");
    stack_size--;
}

static void print() {
    if (stack_size < 1) error("stack underflow");
    printf("%d\n", stack[stack_size - 1]);
}

static void init_call_stack() {
    call_stack_size = 0;
    call_stack = malloc(CALL_STACK_SIZE * sizeof(int));
    if (!call_stack) {
        fprintf(stderr, "Memory allocation failed\n");
        exit(1);
    }
}

static void jmp(int target) {
    pc = target;
}

static void jz(int target) {
    int cond = pop();
    if (cond == 0) {
        pc = target;
    } else {
        pc++;
    }
}

static void call(int target) {
    if (call_stack_size >= CALL_STACK_SIZE) {
        error("call depth");
    }
    call_stack[call_stack_size++] = pc;
    pc = target;
}

static void ret() {
    if (call_stack_size == 0) {
        error("return without call");
    }
    pc = call_stack[--call_stack_size];
    pc++; // Move to next instruction after call
}

static void halt() {
    halted = true;
}

static bool is_label_char(int c) {
    return isalpha(c) || c == '_' || isdigit(c);
}

static bool is_label(const char *s) {
    if (!s || !*s) return false;
    if (!isalpha(*s) && *s != '_') return false;
    for (const char *p = s + 1; *p; p++) {
        if (!isalnum(*p) && *p != '_') return false;
    }
    return true;
}

static bool is_integer(const char *s, int *out) {
    if (!s || !*s) return false;
    char *end;
    errno = 0;
    long val = strtol(s, &end, 10);
    if (end == s || *end != '\0') return false;
    if (errno == ERANGE) return false;
    *out = (int)val;
    return true;
}

static void add_label(const char *name, int target) {
    for (int i = 0; i < label_count; i++) {
        if (strcmp(labels[i].name, name) == 0) {
            error("duplicate label");
        }
    }
    if (label_count >= MAX_LABELS) {
        fprintf(stderr, "Too many labels\n");
        exit(1);
    }
    labels[label_count].name = strdup(name);
    labels[label_count].target = target;
    label_count++;
}

static int find_label(const char *name) {
    for (int i = 0; i < label_count; i++) {
        if (strcmp(labels[i].name, name) == 0) {
            return labels[i].target;
        }
    }
    return -1;
}

static void parse_program() {
    char *line = NULL;
    size_t len = 0;
    int line_num = 0;
    int instr_count = 0;

    while (getline(&line, &len, stdin) != -1) {
        line_num++;
        // Strip comments and surrounding whitespace
        char *hash = strchr(line, '#');
        if (hash) *hash = '\0';
        char *start = line;
        while (isspace(*start)) start++;
        char *end = start + strlen(start) - 1;
        while (end >= start && isspace(*end)) end--;
        end[1] = '\0';

        if (*start == '\0') continue; // Skip empty lines

        // Check for label
        char *colon = strchr(start, ':');
        if (colon && colon[1] == '\0') {
            *colon = '\0';
            if (!is_label(start)) {
                fprintf(stderr, "Bad label at line %d\n", line_num);
                exit(1);
            }
            add_label(start, instr_count);
            continue;
        }

        // Parse instruction
        char *opcode = start;
        char *operand = NULL;
        char *space = strchr(opcode, ' ');
        if (space) {
            *space = '\0';
            operand = space + 1;
            // Trim leading/trailing whitespace from operand
            while (isspace(*operand)) operand++;
            char *op_end = operand + strlen(operand) - 1;
            while (op_end >= operand && isspace(*op_end)) op_end--;
            op_end[1] = '\0';
            if (*operand == '\0') operand = NULL;
        }

        if (instr_count >= MAX_INSTRUCTIONS) {
            fprintf(stderr, "Too many instructions\n");
            exit(1);
        }

        program[instr_count].opcode = strdup(opcode);
        program[instr_count].operand = operand ? strdup(operand) : NULL;
        instr_count++;
    }
    program_size = instr_count;

    // Validate instructions and resolve labels
    for (int i = 0; i < program_size; i++) {
        const char *opcode = program[i].opcode;
        const char *operand = program[i].operand;

        if (strcmp(opcode, "push") == 0) {
            if (!operand) {
                error("bad instruction");
            }
            int val;
            if (!is_integer(operand, &val)) {
                error("bad instruction");
            }
        } else if (strcmp(opcode, "add") == 0 || strcmp(opcode, "sub") == 0 ||
                   strcmp(opcode, "mul") == 0 || strcmp(opcode, "div") == 0 ||
                   strcmp(opcode, "mod") == 0 || strcmp(opcode, "lt") == 0 ||
                   strcmp(opcode, "eq") == 0) {
            if (operand != NULL) error("bad instruction");
        } else if (strcmp(opcode, "dup") == 0 || strcmp(opcode, "swap") == 0 ||
                   strcmp(opcode, "over") == 0 || strcmp(opcode, "drop") == 0 ||
                   strcmp(opcode, "print") == 0 || strcmp(opcode, "halt") == 0) {
            if (operand != NULL) error("bad instruction");
        } else if (strcmp(opcode, "jmp") == 0 || strcmp(opcode, "jz") == 0 ||
                   strcmp(opcode, "call") == 0) {
            if (!operand) error("bad instruction");
            if (!is_label(operand)) error("bad instruction");
            int target = find_label(operand);
            if (target == -1) error("unknown label");
            // Replace operand with target for faster execution
            free(program[i].operand);
            program[i].operand = NULL;
            // We'll store target in operand as a pointer cast (hack for simplicity)
            *(int*)&program[i].operand = target;
        } else if (strcmp(opcode, "ret") == 0) {
            if (operand != NULL) error("bad instruction");
        } else {
            error("bad instruction");
        }
    }
}

static void execute() {
    init_call_stack();
    stack = NULL;
    stack_capacity = 0;
    stack_size = 0;
    pc = 0;
    step_count = 0;
    halted = false;

    while (!halted && pc >= 0 && pc < program_size) {
        if (step_count++ >= STEP_LIMIT) {
            error("step limit");
        }

        const char *opcode = program[pc].opcode;
        int target;

        if (strcmp(opcode, "push") == 0) {
            push(atoi(program[pc].operand));
            pc++;
        } else if (strcmp(opcode, "add") == 0) {
            add();
            pc++;
        } else if (strcmp(opcode, "sub") == 0) {
            sub();
            pc++;
        } else if (strcmp(opcode, "mul") == 0) {
            mul();
            pc++;
        } else if (strcmp(opcode, "div") == 0) {
            div_op();
            pc++;
        } else if (strcmp(opcode, "mod") == 0) {
            mod();
            pc++;
        } else if (strcmp(opcode, "lt") == 0) {
            lt();
            pc++;
        } else if (strcmp(opcode, "eq") == 0) {
            eq();
            pc++;
        } else if (strcmp(opcode, "dup") == 0) {
            dup();
            pc++;
        } else if (strcmp(opcode, "swap") == 0) {
            swap();
            pc++;
        } else if (strcmp(opcode, "over") == 0) {
            over();
            pc++;
        } else if (strcmp(opcode, "drop") == 0) {
            drop();
            pc++;
        } else if (strcmp(opcode, "print") == 0) {
            print();
            pc++;
        } else if (strcmp(opcode, "jmp") == 0) {
            target = (int)(intptr_t)program[pc].operand;
            pc = target;
        } else if (strcmp(opcode, "jz") == 0) {
            target = (int)(intptr_t)program[pc].operand;
            if (pop() == 0) {
                pc = target;
            } else {
                pc++;
            }
        } else if (strcmp(opcode, "call") == 0) {
            target = (int)(intptr_t)program[pc].operand;
            call(target);
        } else if (strcmp(opcode, "ret") == 0) {
            ret();
        } else if (strcmp(opcode, "halt") == 0) {
            halt();
        }
    }
}

int main() {
    parse_program();
    execute();
    return 0;
}
