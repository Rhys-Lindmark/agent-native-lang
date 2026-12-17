package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"regexp"
	"strings"
)

type Instruction struct {
	opcode string
	arg    string
	fCount int
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	var lines []string
	for scanner.Scan() {
		line := scanner.Text()
		if idx := strings.Index(line, "#"); idx != -1 {
			line = line[:idx]
		}
		line = strings.TrimSpace(line)
		if line == "" {
			continue
		}
		lines = append(lines, line)
	}

	labels := make(map[string]int)
	var program []Instruction
	labelRegex := regexp.MustCompile(`^([a-zA-Z_][a-zA-Z0-9_]*):$`)

	for _, line := range lines {
		if matches := labelRegex.FindStringSubmatch(line); len(matches) > 0 {
			name := matches[1]
			if _, exists := labels[name]; exists {
				fmt.Println("ERR duplicate label")
				return
			}
			labels[name] = len(program)
		} else {
			fields := strings.Fields(line)
			if len(fields) == 0 {
				continue
			}
			arg := ""
			if len(fields) > 1 {
				arg = fields[1]
			}
			program = append(program, Instruction{fields[0], arg, len(fields)})
		}
	}

	validOps := map[string]int{
		"push": 1, "add": 0, "sub": 0, "mul": 0, "div": 0, "mod": 0,
		"lt": 0, "eq": 0, "dup": 0, "swap": 0, "over": 0, "drop": 0,
		"print": 0, "jmp": 1, "jz": 1, "call": 1, "ret": 0, "halt": 0,
	}

	for _, inst := range program {
		expected, exists := validOps[inst.opcode]
		if !exists || inst.fCount != expected+1 {
			fmt.Println("ERR bad instruction")
			return
		}
		if inst.opcode == "push" {
			if _, ok := new(big.Int).SetString(inst.arg, 10); !ok {
				fmt.Println("ERR bad instruction")
				return
			}
		}
	}

	for _, inst := range program {
		if inst.opcode == "jmp" || inst.opcode == "jz" || inst.opcode == "call" {
			if _, exists := labels[inst.arg]; !exists {
				fmt.Println("ERR unknown label")
				return
			}
		}
	}

	stack := []*big.Int{}
	callStack := []int{}
	pc := 0
	steps := 0

	for pc < len(program) {
		if steps >= 100000 {
			fmt.Println("ERR step limit")
			return
		}
		steps++
		inst := program[pc]

		switch inst.opcode {
		case "push":
			n := new(big.Int)
			n.SetString(inst.arg, 10)
			stack = append(stack, n)
			pc++
		case "add", "sub", "mul", "div", "mod", "lt", "eq":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			b := stack[len(stack)-1]
			a := stack[len(stack)-2]
			stack = stack[:len(stack)-2]
			res := new(big.Int)
			switch inst.opcode {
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
			pc++
		case "dup":
			if len(stack) < 1 {
				fmt.Println("ERR stack underflow")
				return
			}
			stack = append(stack, new(big.Int).Set(stack[len(stack)-1]))
			pc++
		case "swap":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			stack[len(stack)-1], stack[len(stack)-2] = stack[len(stack)-2], stack[len(stack)-1]
			pc++
		case "over":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				return
			}
			stack = append(stack, new(big.Int).Set(stack[len(stack)-2]))
			pc++
		case "drop":
			if len(stack) < 1 {
				fmt.Println("ERR stack underflow")
				return
			}
			stack = stack[:len(stack)-1]
			pc++
		case "print":
			if len(stack) < 1 {
				fmt.Println("ERR stack underflow")
				return
			}
			fmt.Println(stack[len(stack)-1].String())
			stack = stack[:len(stack)-1]
			pc++
		case "jmp":
			pc = labels[inst.arg]
		case "jz":
			if len(stack) < 1 {
				fmt.Println("ERR stack underflow")
				return
			}
			val := stack[len(stack)-1]
			stack = stack[:len(stack)-1]
			if val.Sign() == 0 {
				pc = labels[inst.arg]
			} else {
				pc++
			}
		case "call":
			if len(callStack) >= 1000 {
				fmt.Println("ERR call depth")
				return
			}
			callStack = append(callStack, pc+1)
			pc = labels[inst.arg]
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

