package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"regexp"
	"strings"
)

type instr struct {
	op   string
	arg  string
	label string // for labels that define a position
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	var lines []string
	for scanner.Scan() {
		line := scanner.Text()
		// Remove comments
		if idx := strings.Index(line, "#"); idx != -1 {
			line = line[:idx]
		}
		line = strings.TrimSpace(line)
		if line == "" {
			continue
		}
		lines = append(lines, line)
	}

	var program []instr
	labels := make(map[string]int)
	labelRegex := regexp.MustCompile(`^([a-zA-Z_][a-zA-Z0-9_]*):$`)
	labelNameRegex := regexp.MustCompile(`^([a-zA-Z_][a-zA-Z0-9_]*)$`)

	// First pass: Parse and check for duplicate labels
	tempProgram := make([]instr, 0)
	for _, line := range lines {
		if matches := labelRegex.FindStringSubmatch(line); len(matches) > 0 {
			name := matches[1]
			if _, exists := labels[name]; exists {
				fmt.Println("ERR duplicate label")
				return
			}
			labels[name] = len(tempProgram)
		} else {
			parts := strings.Fields(line)
			if len(parts) == 0 {
				continue
			}
			op := parts[0]
			arg := ""
			if len(parts) > 1 {
				arg = strings.Join(parts[1:], " ")
			}
			tempProgram = append(tempProgram, instr{op: op, arg: arg})
		}
	}

	// Second pass: Validate instructions and labels
	for i, it := range tempProgram {
		switch it.op {
		case "push":
			if len(strings.Fields(it.arg)) != 1 {
				fmt.Println("ERR bad instruction")
				return
			}
			if _, ok := new(big.Int).SetString(it.arg, 10); !ok {
				fmt.Println("ERR bad instruction")
				return
			}
		case "add", "sub", "mul", "div", "mod", "lt", "eq", "dup", "swap", "over", "drop", "print", "ret", "halt":
			if it.arg != "" {
				fmt.Println("ERR bad instruction")
				return
			}
		case "jmp", "jz", "call":
			if len(strings.Fields(it.arg)) != 1 {
				fmt.Println("ERR bad instruction")
				return
			}
			arg := strings.Fields(it.arg)[0]
			if !labelNameRegex.MatchString(arg) {
				fmt.Println("ERR bad instruction")
				return
			}
			if _, exists := labels[arg]; !exists {
				fmt.Println("ERR unknown label")
				return
			}
		default:
			fmt.Println("ERR bad instruction")
			return
		}
	}

	// Execution
	stack := make([]*big.Int, 0)
	callStack := make([]int, 0)
	pc := 0
	steps := 0

	for pc < len(tempProgram) {
		if steps >= 100000 {
			fmt.Println("ERR step limit")
			return
		}
		steps++
		it := tempProgram[pc]
		pc++

		switch it.op {
		case "push":
			val := new(big.Int)
			val.SetString(it.arg, 10)
			stack = append(stack, val)
		case "add", "sub", "mul", "div", "mod", "lt", "eq":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			b := stack[len(stack)-1]
			a := stack[len(stack)-2]
			stack = stack[:len(stack)-2]

			res := new(big.Int)
			switch it.op {
			case "add": res.Add(a, b)
			case "sub": res.Sub(a, b)
			case "mul": res.Mul(a, b)
			case "div":
				if b.Sign() == 0 {
					fmt.Println("ERR division by zero")
					return
				}
				res.Quo(a, b)
			case "mod":
				if b.Sign() == 0 {
					fmt.Println("ERR division by zero")
					return
				}
				res.Rem(a, b)
			case "lt":
				if a.Cmp(b) < 0 { res.SetInt64(1) } else { res.SetInt64(0) }
			case "eq":
				if a.Cmp(b) == 0 { res.SetInt64(1) } else { res.SetInt64(0) }
			}
			stack = append(stack, res)
		case "dup":
			if len(stack) < 1 {
				fmt.Println("ERR stack underflow")
				return
			}
			stack = append(stack, new(big.Int).Set(stack[len(stack)-1]))
		case "swap":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			stack[len(stack)-1], stack[len(stack)-2] = stack[len(stack)-2], stack[len(stack)-1]
		case "over":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			stack = append(stack, new(big.Int).Set(stack[len(stack)-2]))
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
			fmt.Println(stack[len(stack)-1])
			stack = stack[:len(stack)-1]
		case "jmp":
			pc = labels[it.arg]
		case "jz":
			if len(stack) < 1 {
				fmt.Println("ERR stack underflow")
				return
			}
			val := stack[len(stack)-1]
			stack = stack[:len(stack)-1]
			if val.Sign() == 0 {
				pc = labels[it.arg]
			}
		case "call":
			if len(callStack) >= 1000 {
				fmt.Println("ERR call depth")
				return
			}
			callStack = append(callStack, pc)
			pc = labels[it.arg]
		case "ret":
			if len(callStack) == 0 {
				fmt.Println("ERR return without call")
				return
			}
			pc = callStack[len(callStack)-1]
			callStack = callStack[:len(callStack)-1]
		case "halt":
			return
		}
	}
}
