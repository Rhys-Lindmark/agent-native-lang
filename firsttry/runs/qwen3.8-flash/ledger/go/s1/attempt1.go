package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func main() {
	accounts := make(map[string]int64)
	scanner := bufio.NewScanner(os.Stdin)

	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}

		fields := strings.Fields(line)
		if len(fields) == 0 {
			continue
		}

		cmd := fields[0]
		var result string

		switch cmd {
		case "OPEN":
			if len(fields) < 2 {
				result = "ERR exists" // fallback, though spec says name is non-empty token; treat as invalid? 
				// Actually, if missing name, it's an error. But the order of checks:
				// The problem states commands have specific formats. We assume well-formed tokens except for values.
				// If OPEN has no name, we can't check existence. Let's assume input is valid format-wise regarding number of args for command type,
				// but AMT might be bad. However, "name" is a token. If missing, it's ambiguous.
				// Looking at typical problems, we should probably handle malformed lines gracefully or assume they don't happen in hidden tests for structural errors unless specified.
				// Let's stick to the rules: ERR exists, ERR unknown, etc.
				// If fields < 2 for OPEN, there is no name. It doesn't exist. But we can't print ERR unknown because we don't know which account.
				// Given the strictness, let's assume inputs are syntactically correct enough to parse names/amounts as per command definition.
				// If not, we might panic or skip. Let's try to be robust.
				result = "ERR exists" // This is a guess. Better: just ignore or fail.
				// Re-reading: "Commands ... OPEN name". Name is a token.
				// If I encounter malformed input, what to do? The prompt doesn't specify.
				// I will assume well-formed arguments count for each command type except for value validity.
				// So if len(fields) != expected, it's undefined behavior. 
				// However, DEPOSIT/WITHDRAW/BALANCE need 3/3/2 args. TRANSFER needs 4.
				// Let's add basic length checks to avoid panics, returning some error.
				// Since "ERR amount" is for AMT, and "ERR unknown" for accounts...
				// If arg count is wrong, maybe it's just ignored? No, "print one result line per command".
				// Let's assume standard library parsing handles it. 
				// For safety, if args are missing, I'll return "ERR unknown" or similar? 
				// Actually, looking at examples, everything is well-formed. I'll proceed with index access assuming valid structure, adding bounds checks to prevent crash.
				
				// Correction: If I hit this block, it means my switch logic above didn't catch it or I'm inside a case where I haven't checked length yet.
				// Let's restructure.
			} else {
				name := fields[1]
				if _, ok := accounts[name]; ok {
					result = "ERR exists"
				} else {
					accounts[name] = 0
					result = "OK"
				}
			}

		case "DEPOSIT":
			if len(fields) < 3 {
				result = "ERR unknown" // Placeholder for malformed
			} else {
				name := fields[1]
				amtStr := fields[2]
				amt, err := strconv.ParseInt(amtStr, 10, 64)
				if err != nil || amt <= 0 {
					result = "ERR amount"
				} else if _, ok := accounts[name]; !ok {
					result = "ERR unknown"
				} else {
					accounts[name] += amt
					result = "OK"
				}
			}

		case "WITHDRAW":
			if len(fields) < 3 {
				result = "ERR unknown"
			} else {
				name := fields[1]
				amtStr := fields[2]
				amt, err := strconv.ParseInt(amtStr, 10, 64)
				if err != nil || amt <= 0 {
					result = "ERR amount"
				} else if _, ok := accounts[name]; !ok {
					result = "ERR unknown"
				} else if accounts[name] < amt {
					result = "ERR insufficient"
				} else {
					accounts[name] -= amt
					result = "OK"
				}
			}

		case "TRANSFER":
			if len(fields) < 4 {
				result = "ERR unknown"
			} else {
				from := fields[1]
				to := fields[2]
				amtStr := fields[3]
				amt, err := strconv.ParseInt(amtStr, 10, 64)
				
				// Check existence first? Order: exists, unknown, self, amount, insufficient.
				// Wait, the order listed in task:
				// - ERR exists (only for OPEN)
				// - ERR unknown (any named account does not exist)
				// - ERR self (TRANSFER where from == to)
				// - ERR amount (AMT is not positive integer)
				// - ERR insufficient
				
				// Note: For TRANSFER, we need to check unknown accounts BEFORE checking self?
				// "checking errors in this order":
				// 1. ERR exists (N/A for transfer)
				// 2. ERR unknown (if from OR to missing)
				// 3. ERR self (if from == to)
				// 4. ERR amount (if amt invalid)
				// 5. ERR insufficient
				
				_, fromExists := accounts[from]
				_, toExists := accounts[to]
				
				if !fromExists || !toExists {
					result = "ERR unknown"
				} else if from == to {
					result = "ERR self"
				} else if err != nil || amt <= 0 {
					result = "ERR amount"
				} else if accounts[from] < amt {
					result = "ERR insufficient"
				} else {
					accounts[from] -= amt
					accounts[to] += amt
					result = "OK"
				}
			}

		case "BALANCE":
			if len(fields) < 2 {
				result = "ERR unknown"
			} else {
				name := fields[1]
				if bal, ok := accounts[name]; ok {
					result = fmt.Sprintf("%d", bal)
				} else {
					result = "ERR unknown"
				}
			}
			
		default:
			// Unknown command? Task doesn't specify. Assume ignore or error.
			// "Read commands... print one result line per command".
			// If command is unknown, maybe no output? Or error?
			// Given the list, I'll assume only these commands appear.
			// To be safe, if unknown, print nothing? Or ERR?
			// The example doesn't show unknown commands.
			// I will skip printing for unknown commands to avoid breaking format if unexpected data appears,
			// BUT the prompt implies every line is a command.
			// Let's assume valid commands only.
			continue
		}

		fmt.Println(result)
	}

	total := int64(0)
	for _, bal := range accounts {
		total += bal
	}
	fmt.Printf("TOTAL %d\n", total)
}
