package main

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"strings"
)

type Instr struct {
	Op       string
	Operands []string
}

func isLetterOrUnderscore(c byte) bool {
	return c == '_' || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z')
}

func isAlnumOrUnderscore(c byte) bool {
	return isLetterOrUnderscore(c) || (c >= '0' && c <= '9')
}

func isLabelLine(line string) bool {
	if len(line) == 0 {
		return false
	}
	last := line[len(line)-1]
	if last != ':' {
		return false
	}
	name := line[:len(line)-1]
	if len(name) == 0 {
		return false
	}
	if !isLetterOrUnderscore(name[0]) {
		return false
	}
	for i := 1; i < len(name); i++ {
		if !isAlnumOrUnderscore(name[i]) {
			return false
		}
	}
	return true
}

func parseInteger(s string) (*big.Int, bool) {
	if s == "" {
		return nil, false
	}
	i := new(big.Int)
	_, ok := i.SetString(s, 10)
	return i, ok
}

func truncateDivMod(a, b *big.Int) (*big.Int, *big.Int) {
	q := new(big.Int).Quo(a, b)
	r := new(big.Int).Rem(a, b)
	if r.Sign() != 0 && a.Sign() != r.Sign() {
		if q.Sign() > 0 {
			q.Sub(q, big.NewInt(1))
		} else {
			q.Add(q, big.NewInt(1))
		}
		r = new(big.Int).Sub(a, new(big.Int).Mul(q, b))
	}
	return q, r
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

	type RawInstr struct {
		op    string
		args  []string
		label string
	}

	var raws []RawInstr
	labels := make(map[string]int)
	dupLabel := false

	for _, line := range lines {
		idx := strings.Index(line, "#")
		if idx >= 0 {
			line = line[:idx]
		}
		line = strings.TrimSpace(line)
		if line == "" {
			continue
		}
		if isLabelLine(line) {
			name := line[:len(line)-1]
			if _, exists := labels[name]; exists {
				dupLabel = true
			} else {
				labels[name] = len(raws)
			}
		} else {
			parts := strings.Fields(line)
			if len(parts) == 0 {
				continue
			}
			op := parts[0]
			args := parts[1:]
			raws = append(raws, RawInstr{op: op, args: args})
		}
	}

	if dupLabel {
		fmt.Println("ERR duplicate label")
		os.Exit(0)
	}

	instrs := make([]Instr, len(raws))
	validOps := map[string]bool{
		"push": true, "add": true, "sub": true, "mul": true,
		"div": true, "mod": true, "lt": true, "eq": true,
		"d": true, "swap": true, "over": true, "drop": true,
		"print": true, "jmp": true, "jz": true, "call": true,
		"ret": true, "halt": true,
	}

	badInstruction := false
	unknownLabel := false

	for i, raw := range raws {
		if !validOps[raw.op] {
			badInstruction = true
			break
		}
		switch raw.op {
		case "push":
			if len(raw.args) != 1 {
				badInstruction = true
				break
			}
			_, ok := parseInteger(raw.args[0])
			if !ok {
				badInstruction = true
				break
			}
		case "add", "sub", "mul", "div", "mod", "lt", "eq", "d", "swap", "over", "drop", "print", "ret", "halt":
			if len(raw.args) != 0 {
				badInstruction = true
				break
			}
		case "jmp", "jz", "call":
			if len(raw.args) != 1 {
				badInstruction = true
				break
			}
			if _, exists := labels[raw.args[0]]; !exists {
				unknownLabel = true
				break
			}
		}
		if badInstruction {
			break
		}
		if unknownLabel {
			break
		}
	}

	if badInstruction {
		fmt.Println("ERR bad instruction")
		os.Exit(0)
	}
	if unknownLabel {
		fmt.Println("ERR unknown label")
		os.Exit(0)
	}

	for i, raw := range raws {
		instrs[i] = Instr{Op: raw.op, Operands: raw.args}
	}

	stack := []*big.Int{}
	callStack := []int{}
	pc := 0
	steps := 0
	maxSteps := 100000
	maxCallDepth := 1000

	pushVal := func(v *big.Int) {
		stack = append(stack, v)
	}
	popVal := func() (*big.Int, bool) {
		if len(stack) == 0 {
			return nil, false
		}
		v := stack[len(stack)-1]
		stack = stack[:len(stack)-1]
		return v, true
	}

	for pc < len(instrs) {
		steps++
		if steps > maxSteps {
			fmt.Println("ERR step limit")
			os.Exit(0)
		}
		instr := instrs[pc]
		op := instr.Op
		args := instr.Operands

		switch op {
		case "push":
			v, _ := parseInteger(args[0])
			pushVal(v)
			pc++
		case "add":
			b, ok1 := popVal()
			a, ok2 := popVal()
			if !ok1 || !ok2 {
				fmt.Println("ERR stack underflow")
				os.Exit(0)
			}
			sum := new(big.Int).Add(a, b)
			pushVal(sum)
			pc++
		case "sub":
			b, ok1 := popVal()
			a, ok2 := popVal()
			if !ok1 || !ok2 {
				fmt.Println("ERR stack underflow")
				os.Exit(0)
			}
			diff := new(big.Int).Sub(a, b)
			pushVal(diff)
			pc++
		case "mul":
			b, ok1 := popVal()
			a, ok2 := popVal()
			if !ok1 || !ok2 {
				fmt.Println("ERR stack underflow")
				os.Exit(0)
			}
			prod := new(big.Int).Mul(a, b)
			pushVal(prod)
			pc++
		case "div":
			b, ok1 := popVal()
			a, ok2 := popVal()
			if !ok1 || !ok2 {
				fmt.Println("ERR stack underflow")
				os.Exit(0)
			}
			if b.Sign() == 0 {
				fmt.Println("ERR division by zero")
				os.Exit(0)
			}
			q, _ := truncateDivMod(a, b)
			pushVal(q)
			pc++
		case "mod":
			b, ok1 := popVal()
			a, ok2 := popVal()
			if !ok1 || !ok2 {
				fmt.Println("ERR stack underflow")
				os.Exit(0)
			}
			if b.Sign() == 0 {
				fmt.Println("ERR division by zero")
				os.Exit(0)
			}
			_, r := truncateDivMod(a, b)
			pushVal(r)
			pc++
		case "lt":
			b, ok1 := popVal()
			a, ok2 := popVal()
			if !ok1 || !ok2 {
				fmt.Println("ERR stack underflow")
				os.Exit(0)
			}
			if a.Cmp(b) < 0 {
				pushVal(big.NewInt(1))
			} else {
				pushVal(big.NewInt(0))
			}
			pc++
		case "eq":
			b, ok1 := popVal()
			a, ok2 := popVal()
			if !ok1 || !ok2 {
				fmt.Println("ERR stack underflow")
				os.Exit(0)
			}
			if a.Cmp(b) == 0 {
				pushVal(big.NewInt(1))
			} else {
				pushVal(big.NewInt(0))
			}
			pc++
		case "d": // dup
			if len(stack) == 0 {
				fmt.Println("ERR stack underflow")
				os.Exit(0)
			}
			top := stack[len(stack)-1]
			pushVal(new(big.Int).Set(top))
			pc++
		case "swap":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				os.Exit(0)
			}
			n := len(stack)
			stack[n-1], stack[n-2] = stack[n-2], stack[n-1]
			pc++
		case "over":
			if len(stack) < 2 {
				fmt.Println("ERR stack underflow")
				os.Exit(0)
			}
			n := len(stack)
			pushVal(new(big.Int).Set(stack[n-2]))
			pc++
		case "drop":
			if len(stack) == 0 {
				fmt.Println("ERR stack underflow")
				os.Exit(0)
			}
			stack = stack[:len(stack)-1]
			pc++
		case "print":
			v, ok := popVal()
			if !ok {
				fmt.Println("ERR stack underflow")
				os.Exit(0)
			}
			fmt.Println(v.String())
			pc++
		case "jmp":
			target, exists := labels[args[0]]
			if !exists {
				fmt.Println("ERR unknown label")
				os.Exit(0)
			}
			pc = target
		case "jz":
			v, ok := popVal()
			if !ok {
				fmt.Println("ERR stack underflow")
				os.Exit(0)
			}
			if v.Sign() == 0 {
				target, exists := labels[args[0]]
				if !exists {
					fmt.Println("ERR unknown label")
					os.Exit(0)
				}
				pc = target
			} else {
				pc++
			}
		case "call":
			if len(callStack) >= maxCallDepth {
				fmt.Println("ERR call depth")
				os.Exit(0)
			}
			callStack = append(callStack, pc+1)
			target, exists := labels[args[0]]
			if !exists {
				fmt.Println("ERR unknown label")
				os.Exit(0)
			}
			pc = target
		case "ret":
			if len(callStack) == 0 {
				fmt.Println("ERR return without call")
				os.Exit(0)
			}
			pc = callStack[len(callStack)-1]
			callStack = callStack[:len(callStack)-1]
		case "halt":
			os.Exit(0)
		default:
			fmt.Println("ERR bad instruction")
			os.Exit(0)
		}
	}
	os.Exit(0)
}
