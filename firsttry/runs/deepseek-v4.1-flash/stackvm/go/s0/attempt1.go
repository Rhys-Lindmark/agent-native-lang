package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strings"
)

type instr struct {
	op    string
	args  []string
	label string // for jmp/jz/call: target label name
}

type program struct {
	instrs []instr
	labels map[string]int
}

func isLabelLine(s string) (string, bool) {
	if !strings.HasSuffix(s, ":") {
		return "", false
	}
	name := s[:len(s)-1]
	if name == "" {
		return "", false
	}
	for i, c := range name {
		if c == '_' || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') {
			continue
		}
		if i > 0 && c >= '0' && c <= '9' {
			continue
		}
		return "", false
	}
	return name, true
}

func parsePush(s string) (*big.Int, bool) {
	if s == "" {
		return nil, false
	}
	// must be optional leading '-', then digits
	i := 0
	if s[0] == '-' {
		i = 1
		if len(s) == 1 {
			return nil, false
		}
	}
	for ; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return nil, false
		}
	}
	n := new(big.Int)
	if _, ok := n.SetString(s, 10); !ok {
		return nil, false
	}
	return n, true
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 1024*1024), 1024*1024)

	prog := &program{labels: map[string]int{}}
	var lines []string
	for scanner.Scan() {
		line := scanner.Text()
		if idx := strings.IndexByte(line, '#'); idx >= 0 {
			line = line[:idx]
		}
		line = strings.TrimSpace(line)
		if line == "" {
			continue
		}
		lines = append(lines, line)
	}

	// First pass: build instructions and labels
	var labelDefs []string
	var labelPos []int
	for _, line := range lines {
		if name, ok := isLabelLine(line); ok {
			labelDefs = append(labelDefs, name)
			labelPos = append(labelPos, len(prog.instrs))
			continue
		}
		fields := strings.Fields(line)
		ins := instr{op: fields[0]}
		if len(fields) > 1 {
			ins.args = fields[1:]
		}
		prog.instrs = append(prog.instrs, ins)
	}

	// Check duplicate labels
	seen := map[string]bool{}
	for _, name := range labelDefs {
		if seen[name] {
			fmt.Println("ERR duplicate label")
			return
		}
		seen[name] = true
	}
	for i, name := range labelDefs {
		prog.labels[name] = labelPos[i]
	}

	// Validate instructions in order
	for i := range prog.instrs {
		ins := &prog.instrs[i]
		switch ins.op {
		case "push":
			if len(ins.args) != 1 {
				fmt.Println("ERR bad instruction")
				return
			}
			if _, ok := parsePush(ins.args[0]); !ok {
				fmt.Println("ERR bad instruction")
				return
			}
		case "add", "sub", "mul", "div", "mod", "lt", "eq", "dup", "swap", "over", "drop", "print", "ret", "halt":
			if len(ins.args) != 0 {
				fmt.Println("ERR bad instruction")
				return
			}
		case "jmp", "jz", "call":
			if len(ins.args) != 1 {
				fmt.Println("ERR bad instruction")
				return
			}
			ins.label = ins.args[0]
			if _, ok := prog.labels[ins.label]; !ok {
				fmt.Println("ERR unknown label")
				return
			}
		default:
			fmt.Println("ERR bad instruction")
			return
		}
	}

	// Execute
	var stack []*big.Int
	var callStack []int
	pc := 0
	steps := 0

	pop := func() (*big.Int, bool) {
		if len(stack) == 0 {
			return nil, false
		}
		v := stack[len(stack)-1]
		stack = stack[:len(stack)-1]
		return v, true
	}

	fail := func(msg string) {
		fmt.Println(msg)
		os.Exit(0)
	}

	for {
		if pc >= len(prog.instrs) {
			return
		}
		steps++
		if steps > 100000 {
			fail("ERR step limit")
		}
		ins := &prog.instrs[pc]
		switch ins.op {
		case "push":
			n, _ := parsePush(ins.args[0])
			stack = append(stack, n)
			pc++
		case "add", "sub", "mul", "div", "mod", "lt", "eq":
			b, ok := pop()
			if !ok {
				fail("ERR stack underflow")
			}
			a, ok := pop()
			if !ok {
				fail("ERR stack underflow")
			}
			r := new(big.Int)
			switch ins.op {
			case "add":
				r.Add(a, b)
			case "sub":
				r.Sub(a, b)
			case "mul":
				r.Mul(a, b)
			case "div":
				if b.Sign() == 0 {
					fail("ERR division by zero")
				}
				r.Quo(a, b)
			case "mod":
				if b.Sign() == 0 {
					fail("ERR division by zero")
				}
				r.Rem(a, b)
			case "lt":
				if a.Cmp(b) < 0 {
					r.SetInt64(1)
				}
			case "eq":
				if a.Cmp(b) == 0 {
					r.SetInt64(1)
				}
			}
			stack = append(stack, r)
			pc++
		case "dup":
			if len(stack) == 0 {
				fail("ERR stack underflow")
			}
			v := new(big.Int).Set(stack[len(stack)-1])
			stack = append(stack, v)
			pc++
		case "swap":
			if len(stack) < 2 {
				fail("ERR stack underflow")
			}
			n := len(stack)
			stack[n-1], stack[n-2] = stack[n-2], stack[n-1]
			pc++
		case "over":
			if len(stack) < 2 {
				fail("ERR stack underflow")
			}
			v := new(big.Int).Set(stack[len(stack)-2])
			stack = append(stack, v)
			pc++
		case "drop":
			if _, ok := pop(); !ok {
				fail("ERR stack underflow")
			}
			pc++
		case "print":
			v, ok := pop()
			if !ok {
				fail("ERR stack underflow")
			}
			fmt.Println(v.String())
			pc++
		case "jmp":
			pc = prog.labels[ins.label]
		case "jz":
			v, ok := pop()
			if !ok {
				fail("ERR stack underflow")
			}
			if v.Sign() == 0 {
				pc = prog.labels[ins.label]
			} else {
				pc++
			}
		case "call":
			if len(callStack) >= 1000 {
				fail("ERR call depth")
			}
			callStack = append(callStack, pc+1)
			pc = prog.labels[ins.label]
		case "ret":
			if len(callStack) == 0 {
				fail("ERR return without call")
			}
			pc = callStack[len(callStack)-1]
			callStack = callStack[:len(callStack)-1]
		case "halt":
			return
		}
	}
}
