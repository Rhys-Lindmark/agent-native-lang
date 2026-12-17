package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"
)

type Instruction struct {
	opcode  string
	operand string
}

type Program struct {
	instructions []Instruction
	labels       map[string]int
}

func readProgram(r io.Reader) (Program, string) {
	scanner := bufio.NewScanner(r)
	var prog Program
	labels := make(map[string]int)
	var lines []string

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		if strings.HasPrefix(line, "#") {
			continue
		}
		lines = append(lines, line)
	}

	if err := scanner.Err(); err != nil {
		return prog, "ERR"
	}

	for _, line := range lines {
		if strings.HasSuffix(line, ":") {
			label := strings.TrimSuffix(line, ":")
			if len(label) == 0 {
				return prog, "ERR duplicate label"
			}
			for _, c := range label {
				if !(c == '_' || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9')) {
					return prog, "ERR bad instruction"
				}
			}
			if _, exists := labels[label]; exists {
				return prog, "ERR duplicate label"
			}
			continue
		}
	}

	for _, line := range lines {
		parts := strings.Fields(line)
		if len(parts) == 0 {
			continue
		}
		if strings.HasSuffix(parts[0], ":") {
			continue
		}
		if len(parts) == 1 {
			prog.instructions = append(prog.instructions, Instruction{opcode: parts[0]})
			continue
		}
		if len(parts) != 2 {
			return prog, "ERR bad instruction"
		}
		prog.instructions = append(prog.instructions, Instruction{opcode: parts[0], operand: parts[1]})
	}

	for _, inst := range prog.instructions {
		switch inst.opcode {
		case "push":
			if inst.operand == "" {
				return prog, "ERR bad instruction"
			}
			_, err := strconv.ParseInt(inst.operand, 10, 64)
			if err != nil {
				return prog, "ERR bad instruction"
			}
		case "add", "sub", "mul", "div", "mod", "lt", "eq", "jmp", "jz", "call":
			if inst.operand == "" {
				return prog, "ERR bad instruction"
			}
			if _, exists := labels[inst.operand]; !exists {
				return prog, "ERR unknown label"
			}
		case "dup", "swap", "over", "drop", "print", "halt", "ret":
			if inst.operand != "" {
				return prog, "ERR bad instruction"
			}
		default:
			return prog, "ERR bad instruction"
		}
	}

	for _, line := range lines {
		if strings.HasSuffix(line, ":") {
			label := strings.TrimSuffix(line, ":")
			labels[label] = len(prog.instructions)
			continue
		}
		if strings.HasPrefix(line, "push") {
			prog.instructions = append(prog.instructions, Instruction{opcode: "push", operand: strings.Fields(line)[1]})
			continue
		}
		parts := strings.Fields(line)
		if len(parts) == 1 {
			prog.instructions = append(prog.instructions, Instruction{opcode: parts[0]})
			continue
		}
	}

	prog.labels = labels
	return prog, ""
}

func runProgram(prog Program, w io.Writer) string {
	var stack []int
	var callStack []int
	ip := 0
	stepCount := 0
	var output strings.Builder

	for ip < len(prog.instructions) {
		if stepCount >= 100000 {
			return output.String() + "ERR step limit\n"
		}
		stepCount++

		inst := prog.instructions[ip]
		switch inst.opcode {
		case "push":
			n, _ := strconv.ParseInt(inst.operand, 10, 64)
			stack = append(stack, int(n))
			ip++
		case "add":
			if len(stack) < 2 {
				return output.String() + "ERR stack underflow\n"
			}
			a := stack[len(stack)-2]
			b := stack[len(stack)-1]
			stack = stack[:len(stack)-2]
			stack = append(stack, a+b)
			ip++
		case "sub":
			if len(stack) < 2 {
				return output.String() + "ERR stack underflow\n"
			}
			a := stack[len(stack)-2]
			b := stack[len(stack)-1]
			stack = stack[:len(stack)-2]
			stack = append(stack, a-b)
			ip++
		case "mul":
			if len(stack) < 2 {
				return output.String() + "ERR stack underflow\n"
			}
			a := stack[len(stack)-2]
			b := stack[len(stack)-1]
			stack = stack[:len(stack)-2]
			stack = append(stack, a*b)
			ip++
		case "div":
			if len(stack) < 2 {
				return output.String() + "ERR stack underflow\n"
			}
			a := stack[len(stack)-2]
			b := stack[len(stack)-1]
			if b == 0 {
				return output.String() + "ERR division by zero\n"
			}
			stack = stack[:len(stack)-2]
			stack = append(stack, a/b)
			ip++
		case "mod":
			if len(stack) < 2 {
				return output.String() + "ERR stack underflow\n"
			}
			a := stack[len(stack)-2]
			b := stack[len(stack)-1]
			if b == 0 {
				return output.String() + "ERR division by zero\n"
			}
			stack = stack[:len(stack)-2]
			stack = append(stack, a%b)
			ip++
		case "lt":
			if len(stack) < 2 {
				return output.String() + "ERR stack underflow\n"
			}
			a := stack[len(stack)-2]
			b := stack[len(stack)-1]
			stack = stack[:len(back)-2]
			if a < b {
				stack = append(stack, 1)
			} else {
				stack = append(stack, 0)
			}
			ip++
		case "eq":
			if len(stack) < 2 {
				return output.String() + "ERR stack underflow\n"
			}
			a := stack[len(stack)-2]
			b := stack[len(stack)-1]
			stack = stack[:len(stack)-2]
			if a == b {
				stack = append(stack, 1)
			} else {
				stack = append(stack, 0)
			}
			ip++
		case "dup":
			if len(stack) < 1 {
				return output.String() + "ERR stack underflow\n"
			}
			stack = append(stack, stack[len(stack)-1])
			ip++
		case "swap":
			if len(stack) < 2 {
				return output.String() + "ERR stack underflow\n"
			}
			a := stack[len(stack)-2]
			b := stack[len(stack)-1]
			stack[len(stack)-2] = b
			stack[len(stack)-1] = a
			ip++
		case "over":
			if len(stack) < 2 {
				return output.String() + "ERR stack underflow\n"
			}
			a := stack[len(stack)-2]
			stack = append(stack, a)
			ip++
		case "drop":
			if len(stack) < 1 {
				return output.String() + "ERR stack underflow\n"
			}
			stack = stack[:len(stack)-1]
			ip++
		case "print":
			if len(stack) < 1 {
				return output.String() + "ERR stack underflow\n"
			}
			output.WriteString(fmt.Sprintf("%d\n", stack[len(stack)-1]))
			stack = stack[:len(stack)-1]
			ip++
		case "jmp":
			ip = prog.labels[inst.operand]
		case "jz":
			if len(stack) < 1 {
				return output.String() + "ERR stack underflow\n"
			}
			val := stack[len(stack)-1]
			stack = stack[:len(stack)-1]
			if val == 0 {
				ip = prog.labels[inst.operand]
			} else {
				ip++
			}
		case "call":
			if len(callStack) >= 1000 {
				return output.String() + "ERR call depth\n"
			}
			callStack = append(callStack, ip+1)
			ip = prog.labels[inst.operand]
		case "ret":
			if len(callStack) < 1 {
				return output.String() + "ERR return without call\n"
			}
			ip = callStack[len(callStack)-1]
			callStack = callStack[:len(callStack)-1]
		case "halt":
			return output.String()
		default:
			return output.String() + "ERR bad instruction\n"
		}
	}

	return output.String()
}

func main() {
	prog, err := readProgram(os.Stdin)
	if err != "" {
		fmt.Print(err)
		return
	}
	output := runProgram(prog, os.Stdout)
	fmt.Print(output)
}
