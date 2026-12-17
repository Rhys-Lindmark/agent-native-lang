package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"
	"unicode"
)

type Instruction struct {
	opcode string
	arg    string
}

type Program struct {
	instructions []Instruction
	labels       map[string]int
}

type VM struct {
	stack       []int
	callStack   []int
	pc          int
	stepCount   int
	output      []string
	program     Program
}

func main() {
	program, err := parseProgram(os.Stdin)
	if err != nil {
		fmt.Println(err)
		os.Exit(0)
	}

	vm := &VM{
		stack:     make([]int, 0),
		callStack: make([]int, 0),
		pc:        0,
		stepCount: 0,
		program:   program,
	}

	runVM(vm)
}

func parseProgram(reader io.Reader) (Program, error) {
	scanner := bufio.NewScanner(reader)
	var instructions []Instruction
	labels := make(map[string]int)

	lineNum := 0
	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		lineNum++

		// Skip empty lines
		if line == "" {
			continue
		}

		// Handle comments
		if strings.HasPrefix(line, "#") {
			continue
		}

		// Check for label
		if strings.HasSuffix(line, ":") {
			label := strings.TrimSuffix(line, ":")
			if !isValidLabel(label) {
				return Program{}, fmt.Errorf("ERR duplicate label")
			}
			if _, exists := labels[label]; exists {
				return Program{}, fmt.Errorf("ERR duplicate label")
			}
			labels[label] = len(instructions)
			continue
		}

		// Split into opcode and argument
		parts := strings.Fields(line)
		if len(parts) == 0 {
			continue
		}

		opcode := parts[0]
		var arg string
		if len(parts) > 1 {
			arg = parts[1]
		}

		instructions = append(instructions, Instruction{opcode, arg})
	}

	if err := scanner.Err(); err != nil {
		return Program{}, err
	}

	// Now validate all instructions
	for i, instr := range instructions {
		switch instr.opcode {
		case "push":
			if instr.arg == "" {
				return Program{}, fmt.Errorf("ERR bad instruction")
			}
			if _, err := strconv.ParseInt(instr.arg, 10, 64); err != nil {
				return Program{}, fmt.Errorf("ERR bad instruction")
			}
		case "add", "sub", "mul", "div", "mod", "lt", "eq":
			// No argument needed
		case "dup", "swap", "over", "drop", "print":
			// No argument needed
		case "jmp", "jz", "call":
			if instr.arg == "" {
				return Program{}, fmt.Errorf("ERR bad instruction")
			}
			if !isValidLabel(instr.arg) {
				return Program{}, fmt.Errorf("ERR unknown label")
			}
		case "ret", "halt":
			// No argument needed
		default:
			return Program{}, fmt.Errorf("ERR bad instruction")
		}
	}

	// Check for unknown labels in jmp/jz/call
	for _, instr := range instructions {
		if instr.opcode == "jmp" || instr.opcode == "jz" || instr.opcode == "call" {
			if _, exists := labels[instr.arg]; !exists {
				return Program{}, fmt.Errorf("ERR unknown label")
			}
		}
	}

	return Program{instructions, labels}, nil
}

func isValidLabel(s string) bool {
	if s == "" {
		return false
	}
	if !unicode.IsLetter(rune(s[0])) && s[0] != '_' {
		return false
	}
	for _, r := range s[1:] {
		if !unicode.IsLetter(r) && !unicode.IsDigit(r) && r != '_' {
			return false
		}
	}
	return true
}

func runVM(vm *VM) {
	for vm.pc < len(vm.program.instructions) {
		if vm.stepCount >= 100000 {
			fmt.Println("ERR step limit")
			for _, line := range vm.output {
				fmt.Println(line)
			}
			os.Exit(0)
		}
		vm.stepCount++

		instr := vm.program.instructions[vm.pc]

		switch instr.opcode {
		case "push":
			n, _ := strconv.ParseInt(instr.arg, 10, 64)
			vm.stack = append(vm.stack, int(n))
			vm.pc++
		case "add":
			if len(vm.stack) < 2 {
				printOutputAndError(vm, "ERR stack underflow")
				return
			}
			b := vm.stack[len(vm.stack)-1]
			a := vm.stack[len(vm.stack)-2]
			vm.stack = vm.stack[:len(vm.stack)-2]
			vm.stack = append(vm.stack, a+b)
			vm.pc++
		case "sub":
			if len(vm.stack) < 2 {
				printOutputAndError(vm, "ERR stack underflow")
				return
			}
			b := vm.stack[len(vm.stack)-1]
			a := vm.stack[len(vm.stack)-2]
			vm.stack = vm.stack[:len(vm.stack)-2]
			vm.stack = append(vm.stack, a-b)
			vm.pc++
		case "mul":
			if len(vm.stack) < 2 {
				printOutputAndError(vm, "ERR stack underflow")
				return
			}
			b := vm.stack[len(vm.stack)-1]
			a := vm.stack[len(vm.stack)-2]
			vm.stack = vm.stack[:len(vm.stack)-2]
			vm.stack = append(vm.stack, a*b)
			vm.pc++
		case "div":
			if len(vm.stack) < 2 {
				printOutputAndError(vm, "ERR stack underflow")
				return
			}
			b := vm.stack[len(vm.stack)-1]
			a := vm.stack[len(vm.stack)-2]
			if b == 0 {
				printOutputAndError(vm, "ERR division by zero")
				return
			}
			vm.stack = vm.stack[:len(vm.stack)-2]
			vm.stack = append(vm.stack, a/b)
			vm.pc++
		case "mod":
			if len(vm.stack) < 2 {
				printOutputAndError(vm, "ERR stack underflow")
				return
			}
			b := vm.stack[len(vm.stack)-1]
			a := vm.stack[len(vm.stack)-2]
			if b == 0 {
				printOutputAndError(vm, "ERR division by zero")
				return
			}
			vm.stack = vm.stack[:len(vm.stack)-2]
			vm.stack = append(vm.stack, a%b)
			vm.pc++
		case "lt":
			if len(vm.stack) < 2 {
				printOutputAndError(vm, "ERR stack underflow")
				return
			}
			b := vm.stack[len(vm.stack)-1]
			a := vm.stack[len(vm.stack)-2]
			vm.stack = vm.stack[:len(vm.stack)-2]
			if a < b {
				vm.stack = append(vm.stack, 1)
			} else {
				vm.stack = append(vm.stack, 0)
			}
			vm.pc++
		case "eq":
			if len(vm.stack) < 2 {
				printOutputAndError(vm, "ERR stack underflow")
				return
			}
			b := vm.stack[len(vm.stack)-1]
			a := vm.stack[len(vm.stack)-2]
			vm.stack = vm.stack[:len(vm.stack)-2]
			if a == b {
				vm.stack = append(vm.stack, 1)
			} else {
				vm.stack = append(vm.stack, 0)
			}
			vm.pc++
		case "dup":
			if len(vm.stack) < 1 {
				printOutputAndError(vm, "ERR stack underflow")
				return
			}
			vm.stack = append(vm.stack, vm.stack[len(vm.stack)-1])
			vm.pc++
		case "swap":
			if len(vm.stack) < 2 {
				printOutputAndError(vm, "ERR stack underflow")
				return
			}
			a := vm.stack[len(vm.stack)-2]
			b := vm.stack[len(vm.stack)-1]
			vm.stack[len(vm.stack)-2] = b
			vm.stack[len(vm.stack)-1] = a
			vm.pc++
		case "over":
			if len(vm.stack) < 2 {
				printOutputAndError(vm, "ERR stack underflow")
				return
			}
			a := vm.stack[len(vm.stack)-2]
			vm.stack = append(vm.stack, a)
			vm.pc++
		case "drop":
			if len(vm.stack) < 1 {
				printOutputAndError(vm, "ERR stack underflow")
				return
			}
			vm.stack = vm.stack[:len(vm.stack)-1]
			vm.pc++
		case "print":
			if len(vm.stack) < 1 {
				printOutputAndError(vm, "ERR stack underflow")
				return
			}
			vm.output = append(vm.output, strconv.Itoa(vm.stack[len(vm.stack)-1]))
			vm.stack = vm.stack[:len(vm.stack)-1]
			vm.pc++
		case "jmp":
			vm.pc = vm.program.labels[instr.arg]
		case "jz":
			if len(vm.stack) < 1 {
				printOutputAndError(vm, "ERR stack underflow")
				return
			}
			val := vm.stack[len(vm.stack)-1]
			vm.stack = vm.stack[:len(vm.stack)-1]
			if val == 0 {
				vm.pc = vm.program.labels[instr.arg]
			} else {
				vm.pc++
			}
		case "call":
			if len(vm.callStack) >= 1000 {
				printOutputAndError(vm, "ERR call depth")
				return
			}
			vm.callStack = append(vm.callStack, vm.pc+1)
			vm.pc = vm.program.labels[instr.arg]
		case "ret":
			if len(vm.callStack) < 1 {
				printOutputAndError(vm, "ERR return without call")
				return
			}
			vm.pc = vm.callStack[len(vm.callStack)-1]
			vm.callStack = vm.callStack[:len(vm.callStack)-1]
		case "halt":
			return
		default:
			printOutputAndError(vm, "ERR bad instruction")
			return
		}
	}
}

func printOutputAndError(vm *VM, err string) {
	for _, line := range vm.output {
		fmt.Println(line)
	}
	fmt.Println(err)
}
