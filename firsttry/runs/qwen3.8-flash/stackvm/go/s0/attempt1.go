package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strings"
)

// Instruction represents a parsed instruction or label definition.
type Instruction struct {
	Opcode   string
	Operands []string
	Label    string // non-empty if this is a label definition line
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	var lines []string
	for {
		line, err := reader.ReadString('\n')
		if err != nil {
			break
		}
		lines = append(lines, line)
	}

	// Lexing phase: process each line
	var instructions []Instruction
	labels := make(map[string]int) // label name -> index in instructions slice where the next instruction starts
	labelSet := make(map[string]bool)

	for _, rawLine := range lines {
		// Strip comment
		if idx := strings.Index(rawLine, "#"); idx >= 0 {
			rawLine = rawLine[:idx]
		}
		trimmed := strings.TrimSpace(rawLine)
		if trimmed == "" {
			continue
		}

		// Check if it's a label definition
		if len(trimmed) > 1 && trimmed[len(trimmed)-1] == ':' {
			name := trimmed[:len(trimmed)-1]
			if isValidLabelName(name) {
				if labelSet[name] {
					fmt.Println("ERR duplicate label")
					return
				}
				labelSet[name] = true
				instructions = append(instructions, Instruction{Label: name})
				continue
			}
		}

		// It's an instruction
		fields := strings.Fields(trimmed)
		if len(fields) == 0 {
			continue
		}
		opcode := fields[0]
		operands := fields[1:]
		instructions = append(instructions, Instruction{Opcode: opcode, Operands: operands})
	}

	// Build label map: for each label entry, find the index of the next actual instruction
	// We need to map label name -> index in instructions where execution should jump TO.
	// The label line itself is at some index i. The next instruction is at index j > i where instructions[j].Label == "".
	labelIndexMap := make(map[string]int)
	for i, inst := range instructions {
		if inst.Label != "" {
			// Find the next non-label instruction
			j := i + 1
			for j < len(instructions) && instructions[j].Label != "" {
				j++
			}
			if j >= len(instructions) {
				// Label at end with no following instruction - this might be okay depending on spec, but let's handle it.
				// If there's no instruction after, jumping here would go past the end. We'll store j which equals len(instructions).
				labelIndexMap[inst.Label] = j
			} else {
				labelIndexMap[inst.Label] = j
			}
		}
	}

	// Validation phase: check all instructions for bad syntax and unknown labels
	validOpcodes := map[string]int{
		"push":  1,
		"add":   0,
		"sub":   0,
		"mul":   0,
		"div":   0,
		"mod":   0,
		"lt":    0,
		"eq":    0,
		"dup":   0,
		"swap":  0,
		"over":  0,
		"drop":  0,
		"print": 0,
		"jmp":   1,
		"jz":    1,
		"call":  1,
		"ret":   0,
		"halt":  0,
	}

	for _, inst := range instructions {
		if inst.Label != "" {
			continue
		}
		opcode := inst.Opcode
		operands := inst.Operands

		expectedOperandCount, exists := validOpcodes[opcode]
		if !exists {
			fmt.Println("ERR bad instruction")
			return
		}
		if len(operands) != expectedOperandCount {
			fmt.Println("ERR bad instruction")
			return
		}

		// Additional checks for specific opcodes
		switch opcode {
		case "push":
			// Operand must be a valid integer (decimal, optional leading -)
			valStr := operands[0]
			if !isValidInteger(valStr) {
				fmt.Println("ERR bad instruction")
				return
			}
		case "jmp", "jz", "call":
			labelName := operands[0]
			if _, ok := labelIndexMap[labelName]; !ok {
				fmt.Println("ERR unknown label")
				return
			}
		}
	}

	// Execution phase
	stack := make([]*big.Int, 0)
	callStack := make([]int, 0) // stores return indices (index into instructions array)
	ip := 0                     // current instruction pointer (index into instructions)
	stepCount := 0              // number of steps executed so far

	const maxSteps = 100000     // we stop when about to execute the 100001st instruction
	const maxCallDepth = 1000

	for ip < len(instructions) {
		inst := instructions[ip]

		// Skip label definitions during execution
		if inst.Label != "" {
			ip++
			continue
		}

		// Step limit check: before executing, increment step count
		stepCount++
		if stepCount > maxSteps {
			fmt.Println("ERR step limit")
			return
		}

		opcode := inst.Opcode
		operands := inst.Operands

		switch opcode {
		case "push":
			valStr := operands[0]
			num := new(big.Int)
			_, ok := num.SetString(valStr, 10)
			if !ok {
				// Should have been caught in validation, but just in case
				fmt.Println("ERR bad instruction")
				return
			}
			stack = append(stack, num)

		case "add":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			b := stack[len(stack)-1]
			a := stack[len(stack)-2]
			stack = stack[:len(stack)-2]
			result := new(big.Int).Add(a, b)
			stack = append(stack, result)

		case "sub":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			b := stack[len(stack)-1]
			a := stack[len(stack)-2]
			stack = stack[:len(stack)-2]
			result := new(big.Int).Sub(a, b)
			stack = append(stack, result)

		case "mul":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			b := stack[len(stack)-1]
			a := stack[len(stack)-2]
			stack = stack[:len(stack)-2]
			result := new(big.Int).Mul(a, b)
			stack = append(stack, result)

		case "div":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			b := stack[len(stack)-1]
			a := stack[len(stack)-2]
			stack = stack[:len(stack)-2]
			if b.Sign() == 0 {
				fmt.Println("ERR division by zero")
				return
			}
			// Truncated toward zero quotient
			q := new(big.Int).Quo(a, b)
			stack = append(stack, q)

		case "mod":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			b := stack[len(stack)-1]
			a := stack[len(stack)-2]
			stack = stack[:len(stack)-2]
			if b.Sign() == 0 {
				fmt.Println("ERR division by zero")
				return
			}
			// Remainder with sign of a
			r := new(big.Int).Rem(a, b)
			stack = append(stack, r)

		case "lt":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			b := stack[len(stack)-1]
			a := stack[len(stack)-2]
			stack = stack[:len(stack)-2]
			if a.Cmp(b) < 0 {
				stack = append(stack, big.NewInt(1))
			} else {
				stack = append(stack, big.NewInt(0))
			}

		case "eq":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			b := stack[len(stack)-1]
			a := stack[len(stack)-2]
			stack = stack[:len(stack)-2]
			if a.Cmp(b) == 0 {
				stack = append(stack, big.NewInt(1))
			} else {
				stack = append(stack, big.NewInt(0))
			}

		case "dup":
			if len(stack) < 1 {
				fmt.Println("ERR stack underflow")
				return
			}
			top := stack[len(stack)-1]
			stack = append(stack, top)

		case "swap":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			n := len(stack)
			stack[n-1], stack[n-2] = stack[n-2], stack[n-1]

		case "over":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			second := stack[len(stack)-2]
			stack = append(stack, second)

		case "drop":
			if len(stack) < 1 {
				fmt.Println("ERR stack underflow")
				return
			}
			stack = stack[:len(stack)-1]

		case "print":
			if len(stack) < 1 {
				fmt.Println("ERR stack underflow")
				return
			}
			top := stack[len(stack)-1]
			stack = stack[:len(stack)-1]
			fmt.Println(top.String())

		case "jmp":
			labelName := operands[0]
			targetIdx, ok := labelIndexMap[labelName]
			if !ok {
				// Should have been caught in validation
				fmt.Println("ERR unknown label")
				return
			}
			ip = targetIdx
			continue // don't increment ip below

		case "jz":
			if len(stack) < 1 {
				fmt.Println("ERR stack underflow")
				return
			}
			val := stack[len(stack)-1]
			stack = stack[:len(stack)-1]
			if val.Sign() == 0 {
				labelName := operands[0]
				targetIdx, ok := labelIndexMap[labelName]
				if !ok {
					fmt.Println("ERR unknown label")
					return
				}
				ip = targetIdx
				continue // don't increment ip below
			}

		case "call":
			if len(callStack) >= maxCallDepth {
				fmt.Println("ERR call depth")
				return
			}
			labelName := operands[0]
			targetIdx, ok := labelIndexMap[labelName]
			if !ok {
				fmt.Println("ERR unknown label")
				return
			}
			// Push return position: the next instruction after this one
			returnIP := ip + 1
			callStack = append(callStack, returnIP)
			ip = targetIdx
			continue // don't increment ip below

		case "ret":
			if len(callStack) == 0 {
				fmt.Println("ERR return without call")
				return
			}
			returnIP := callStack[len(callStack)-1]
			callStack = callStack[:len(callStack)-1]
			ip = returnIP
			continue // don't increment ip below

		case "halt":
			return

		default:
			// Should not reach here due to validation
			fmt.Println("ERR bad instruction")
			return
		}

		ip++
	}

	// Normal termination (ran off the end of instructions)
	os.Exit(0)
}

func isValidLabelName(name string) bool {
	if len(name) == 0 {
		return false
	}
	for i, ch := range name {
		if i == 0 {
			if !(ch == '_' || (ch >= 'a' && ch <= 'z') || (ch >= 'A' && ch <= 'Z')) {
				return false
			}
		} else {
			if !(ch == '_' || (ch >= 'a' && ch <= 'z') || (ch >= 'A' && ch <= 'Z') || (ch >= '0' && ch <= '9')) {
				return false
			}
		}
	}
	return true
}

func isValidInteger(s string) bool {
	if s == "" {
		return false
	}
	i := 0
	if s[0] == '-' {
		i = 1
		if i >= len(s) {
			return false
		}
	}
	for ; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return false
		}
	}
	return true
}
