package main

import (
	"bufio"
	"fmt"
	"io"
	"math/big"
	"os"
	"strings"
)

type instr struct {
	op   string
	arg  string
	n    *big.Int
	line int
}

type label struct {
	idx int
}

func main() {
	data, _ := io.ReadAll(os.Stdin)
	lines := strings.Split(string(data), "\n")

	var prog []instr
	labels := map[string]int{}
	labelDefined := map[string]bool{}

	// Parse
	for _, raw := range lines {
		// strip comment
		if i := strings.IndexByte(raw, '#'); i >= 0 {
			raw = raw[:i]
		}
		line := strings.TrimSpace(raw)
		if line == "" {
			continue
		}
		// Check label
		if strings.HasSuffix(line, ":") {
			name := line[:len(line)-1]
			if isValidLabel(name) {
				if labelDefined[name] {
					fmt.Println("ERR duplicate label")
					return
				}
				labelDefined[name] = true
				labels[name] = len(prog)
				continue
			}
		}
		// Instruction
		parts := strings.Fields(line)
		op := parts[0]
		var arg string
		if len(parts) > 1 {
			arg = parts[1]
		}
		prog = append(prog, instr{op: op, arg: arg})
	}

	// Validate
	// duplicate labels already checked during parse
	for i := range prog {
		ins := &prog[i]
		switch ins.op {
		case "push":
			if len(ins.arg) == 0 || strings.ContainsAny(ins.arg, " \t") {
				fmt.Println("ERR bad instruction")
				return
			}
			// check if arg came from more than one field
			// We stored only first arg; need to re-check field count
			// Actually need to re-parse: we lost count. Let's redo.
		}
	}

	// Redo validation properly with field counts
	// We need to re-parse to know operand counts. Let's restructure.
	_ = prog
	_ = labels
	_ = labelDefined

	// Restart parse with field counts
	prog = nil
	labels = map[string]int{}
	labelDefined = map[string]bool{}

	for _, raw := range lines {
		if i := strings.IndexByte(raw, '#'); i >= 0 {
			raw = raw[:i]
		}
		line := strings.TrimSpace(raw)
		if line == "" {
			continue
		}
		if strings.HasSuffix(line, ":") {
			name := line[:len(line)-1]
			if isValidLabel(name) {
				if labelDefined[name] {
					fmt.Println("ERR duplicate label")
					return
				}
				labelDefined[name] = true
				labels[name] = len(prog)
				continue
			}
		}
		parts := strings.Fields(line)
		prog = append(prog, instr{op: parts[0], fields: parts})
	}

	for i := range prog {
		ins := &prog[i]
		parts := ins.fields
		op := ins.op
		bad := false
		switch op {
		case "push":
			if len(parts) != 2 {
				bad = true
			} else {
				n := new(big.Int)
				_, ok := n.SetString(parts[1], 10)
				if !ok {
					bad = true
				} else {
					ins.n = n
				}
			}
		case "add", "sub", "mul", "div", "mod", "lt", "eq", "dup", "swap", "over", "drop", "print", "ret", "halt":
			if len(parts) != 1 {
				bad = true
			}
		case "jmp", "jz", "call":
			if len(parts) != 2 {
				bad = true
			}
		default:
			bad = true
		}
		if bad {
			fmt.Println("ERR bad instruction")
			return
		}
	}

	// Check labels
	for i := range prog {
		ins := &prog[i]
		switch ins.op {
		case "jmp", "jz", "call":
			if _, ok := labels[ins.fields[1]]; !ok {
				fmt.Println("ERR unknown label")
				return
			}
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
	push := func(v *big.Int) {
		stack = append(stack, v)
	}

	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()

	fail := func(msg string) {
		out.Flush()
		fmt.Println(msg)
	}

	for pc < len(prog) {
		if steps >= 100000 {
			fail("ERR step limit")
			return
		}
		steps++
		ins := &prog[pc]
		switch ins.op {
		case "push":
			push(new(big.Int).Set(ins.n))
			pc++
		case "add", "sub", "mul", "div", "mod", "lt", "eq":
			b, ok := pop()
			if !ok {
				fail("ERR stack underflow")
				return
			}
			a, ok := pop()
			if !ok {
				fail("ERR stack underflow")
				return
			}
			var r *big.Int
			switch ins.op {
			case "add":
				r = new(big.Int).Add(a, b)
			case "sub":
				r = new(big.Int).Sub(a, b)
			case "mul":
				r = new(big.Int).Mul(a, b)
			case "div":
				if b.Sign() == 0 {
					fail("ERR division by zero")
					return
				}
				r = new(big.Int).Quo(a, b)
			case "mod":
				if b.Sign() == 0 {
					fail("ERR division by zero")
					return
				}
				r = new(big.Int).Rem(a, b)
			case "lt":
				if a.Cmp(b) < 0 {
					r = big.NewInt(1)
				} else {
					r = big.NewInt(0)
				}
			case "eq":
				if a.Cmp(b) == 0 {
					r = big.NewInt(1)
				} else {
					r = big.NewInt(0)
				}
			}
			push(r)
			pc++
		case "dup":
			if len(stack) == 0 {
				fail("ERR stack underflow")
				return
			}
			push(new(big.Int).Set(stack[len(stack)-1]))
			pc++
		case "swap":
			if len(stack) < 2 {
				fail("ERR stack underflow")
				return
			}
			n := len(stack)
			stack[n-1], stack[n-2] = stack[n-2], stack[n-1]
			pc++
		case "over":
			if len(stack) < 2 {
				fail("ERR stack underflow")
				return
			}
			push(new(big.Int).Set(stack[len(stack)-2]))
			pc++
		case "drop":
			if len(stack) == 0 {
				fail("ERR stack underflow")
				return
			}
			stack = stack[:len(stack)-1]
			pc++
		case "print":
			v, ok := pop()
			if !ok {
				fail("ERR stack underflow")
				return
			}
			out.WriteString(v.String())
			out.WriteByte('\n')
			pc++
		case "jmp":
			pc = labels[ins.fields[1]]
		case "jz":
			v, ok := pop()
			if !ok {
				fail("ERR stack underflow")
				return
			}
			if v.Sign() == 0 {
				pc = labels[ins.fields[1]]
			} else {
				pc++
			}
		case "call":
			if len(callStack) >= 1000 {
				fail("ERR call depth")
				return
			}
			callStack = append(callStack, pc+1)
			pc = labels[ins.fields[1]]
		case "ret":
			if len(callStack) == 0 {
				fail("ERR return without call")
				return
			}
			pc = callStack[len(callStack)-1]
			callStack = callStack[:len(callStack)-1]
		case "halt":
			out.Flush()
			return
		}
	}
	out.Flush()
}

func isValidLabel(s string) bool {
	if len(s) == 0 {
		return false
	}
	c := s[0]
	if !(c == '_' || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z')) {
		return false
	}
	for i := 1; i < len(s); i++ {
		c := s[i]
		if !(c == '_' || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9')) {
			return false
		}
	}
	return true
}
