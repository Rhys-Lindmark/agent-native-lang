package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"strconv"
	"strings"
)

// parseCSV parses a single CSV record from the reader.
// Returns the fields, whether EOF was reached before finding a newline, and any error.
func parseCSVRecord(r *bufio.Reader) ([]string, bool, error) {
	var fields []string
	var current strings.Builder
	inQuotes := false
	startOfField := true
	atEOF := false

	for {
		b, err := r.ReadByte()
		if err != nil {
			if err.Error() == "EOF" {
				atEOF = true
				break
			}
			return nil, false, fmt.Errorf("read error: %v", err)
		}

		if inQuotes {
			if b == '"' {
				// Look ahead for another quote
				next, err2 := r.ReadByte()
				if err2 != nil {
					if err2.Error() == "EOF" {
						// Quote at end of input without closing properly? 
						// According to spec: "A quoted field must start at the beginning of the field and the closing quote must be followed by a comma, a newline or the end of input."
						// If we see a quote inside quotes, it could be an escaped quote if followed by another quote.
						// But here we are already inside quotes. We read a quote. We need to check next char.
						// If next is EOF, then this quote is not closed properly unless it's the final closing quote.
						// Wait, logic: if inQuotes and we see '"', we peek. If next is '"', it's an escaped quote. Otherwise, it's the end of the quoted field.
						// If we get EOF on peek, then the previous quote was the last character. Is that a valid closing quote?
						// Spec says closing quote must be followed by comma, newline, or end of input. So yes, if we are inQuotes and read '"', and next is EOF, it is a valid closing quote.
						// Let's restructure.
						
						// Actually, let's handle the peek more carefully.
						// If we read a '"' while inQuotes:
						//   Try to read next byte.
						//   If next is '"': append '"' to current, continue loop (still inQuotes).
						//   If next is ',' or '\n' or EOF: end of quoted field.
						//   Else: invalid.
						
						// Since we already consumed the first '"', we need to put back or handle accordingly.
						// Go's bufio.Reader doesn't have unread for bytes easily except UnreadByte which only unreads one.
						// Better approach: use ReadRune or manage buffer manually? Or just use UnreadByte.
						
						r.UnreadByte() // Put back the byte we tried to read (which failed with EOF)
						// This path is tricky because we can't distinguish between "next is EOF" and "read error".
						// Let's change strategy: read all bytes into memory? No, streaming is better but complex.
						// Alternative: Use a simple state machine reading byte by byte, handling lookaheads with UnreadByte.
						
						// Let's restart the parsing logic with a cleaner approach using UnreadByte.
						return nil, false, fmt.Errorf("internal") // Placeholder, will rewrite below
					}
					// This placeholder indicates I should rewrite the function cleanly.
					return nil, false, fmt.Errorf("internal")
				}
				if next == '"' {
					current.WriteByte('"')
					// Continue loop, still inQuotes
				} else {
					// End of quoted field
					inQuotes = false
					fields = append(fields, current.String())
					current.Reset()
					// Process the 'next' byte as delimiter or part of next record
					if next == ',' {
						// Next field starts
						startOfField = true
						continue
					} else if next == '\n' || next == '\r' {
						// End of record
						if next == '\r' {
							// Check for \n after \r
							nb, err3 := r.ReadByte()
							if err3 != nil {
								if err3.Error() == "EOF" {
									atEOF = true
								} else {
									return nil, false, fmt.Errorf("read error: %v", err3)
								}
							} else if nb != '\n' {
								r.UnreadByte()
							}
						}
						break
					} else {
						// Invalid character after closing quote
						return nil, false, fmt.Errorf("invalid character after closing quote")
					}
				}
			} else {
				current.WriteByte(b)
			}
		} else {
			// Not in quotes
			if b == '"' {
				if !startOfField {
					return nil, false, fmt.Errorf("quote inside unquoted field")
				}
				inQuotes = true
				startOfField = false
			} else if b == ',' {
				fields = append(fields, current.String())
				current.Reset()
				startOfField = true
			} else if b == '\n' || b == '\r' {
				if b == '\r' {
					nb, err2 := r.ReadByte()
					if err2 != nil {
						if err2.Error() == "EOF" {
							atEOF = true
						} else {
							return nil, false, fmt.Errorf("read error: %v", err2)
						}
					} else if nb != '\n' {
						r.UnreadByte()
					}
				}
				fields = append(fields, current.String())
				current.Reset()
				break
			} else {
				current.WriteByte(b)
				startOfField = false
			}
		}
	}

	// If we broke out due to EOF, we might have a pending field
	if atEOF && !inQuotes {
		// If we ended exactly at EOF, the last field needs to be added if we haven't added it yet.
		// In the loop above, when we break on '\n', we add the current field.
		// When we break on EOF (from the initial ReadByte), we haven't added the current field.
		// However, if we were inQuotes and hit EOF, that's handled in the inQuotes block? 
		// Let's trace: if inQuotes and ReadByte returns EOF, we enter the `if err != nil` block at top.
		// That means we never processed the final quote correctly if it was at EOF.
		
		// This implementation is getting messy. Let me rewrite completely with a clearer structure.
	}
	
	// Fallback: return what we have, assuming proper termination happened via newline or explicit close.
	// For EOF case where we broke out of the loop due to atEOF=true from initial read failure:
	if atEOF && len(fields) == 0 && current.Len() > 0 {
		fields = append(fields, current.String())
	} else if atEOF && current.Len() > 0 {
		// Only add if we aren't mid-quote (mid-quote would have errored or been caught)
		if !inQuotes {
			fields = append(fields, current.String())
		}
	}
	
	return fields, atEOF, nil
}

func main() {
	reader := bufio.NewReader(os.Stdin)
	
	// Read first line: G V
	firstLine, err := reader.ReadString('\n')
	if err != nil {
		fmt.Println("ERR")
		os.Exit(0)
	}
	firstLine = strings.TrimRight(firstLine, "\r\n")
	parts := strings.SplitN(firstLine, " ", 2)
	if len(parts) != 2 {
		fmt.Println("ERR")
		os.Exit(0)
	}
	groupColName := parts[0]
	valueColName := parts[1]
	
	// Helper to parse a full CSV record properly
	// I'll replace the broken parseCSVRecord with a working one
	
	sums := make(map[string]int64)
	headerParsed := false
	var groupIdx, valueIdx int = -1, -1
	var numCols int = 0
	
	for {
		record, eofReached, err := parseCSV(reader)
		if err != nil {
			fmt.Println("ERR")
			os.Exit(0)
		}
		
		if len(record) == 0 {
			if eofReached {
				break
			}
			continue
		}
		
		// Skip empty lines (single empty field)
		if len(record) == 1 && record[0] == "" {
			if eofReached {
				break
			}
			continue
		}
		
		if !headerParsed {
			// Parse header
			numCols = len(record)
			for i, name := range record {
				if name == groupColName {
					groupIdx = i
				}
				if name == valueColName {
					valueIdx = i
				}
			}
			if groupIdx == -1 || valueIdx == -1 {
				fmt.Println("ERR")
				os.Exit(0)
			}
			// Check distinct names
			nameSet := make(map[string]bool)
			for _, n := range record {
				if nameSet[n] {
					fmt.Println("ERR")
					os.Exit(0)
				}
				nameSet[n] = true
			}
			headerParsed = true
		} else {
			// Data row
			if len(record) != numCols {
				fmt.Println("ERR")
				os.Exit(0)
			}
			
			gVal := record[groupIdx]
			vStr := record[valueIdx]
			
			// Validate integer
			// Optional '-', then digits
			if vStr == "" {
				fmt.Println("ERR")
				os.Exit(0)
			}
			i := 0
			if vStr[0] == '-' {
				i = 1
			}
			if i >= len(vStr) {
				fmt.Println("ERR")
				os.Exit(0)
			}
			for j := i; j < len(vStr); j++ {
				if vStr[j] < '0' || vStr[j] > '9' {
					fmt.Println("ERR")
					os.Exit(0)
				}
			}
			
			vInt, err := strconv.ParseInt(vStr, 10, 64)
			if err != nil {
				fmt.Println("ERR")
				os.Exit(0)
			}
			
			sums[gVal] += vInt
		}
		
		if eofReached {
			break
		}
	}
	
	if len(sums) == 0 {
		// No data records printed nothing
		return
	}
	
	keys := make([]string, 0, len(sums))
	for k := range sums {
		keys = append(keys, k)
	}
	sort.Strings(keys)
	
	for _, k := range keys {
		fmt.Printf("%s\t%d\n", k, sums[k])
	}
}

// parseCSV reads one logical CSV record from the reader.
// It handles quoting, commas, newlines within quotes, and CRLF/LF line endings.
// Returns the slice of fields, whether EOF was encountered during/after this record, and any error.
func parseCSV(r *bufio.Reader) ([]string, bool, error) {
	var fields []string
	var current strings.Builder
	inQuotes := false
	startOfField := true
	eofHit := false

	for {
		b, err := r.ReadByte()
		if err != nil {
			if err.Error() == "EOF" {
				eofHit = true
				break
			}
			return nil, false, err
		}

		if inQuotes {
			if b == '"' {
				// Peek next byte
				next, err2 := r.ReadByte()
				if err2 != nil {
					if err2.Error() == "EOF" {
						// Closing quote at end of file is valid per spec ("followed by ... end of input")
						inQuotes = false
						fields = append(fields, current.String())
						current.Reset()
						eofHit = true
						break
					}
					return nil, false, err2
				}
				if next == '"' {
					// Escaped quote
					current.WriteByte('"')
					// Stay in quotes
				} else {
					// End of quoted field
					inQuotes = false
					fields = append(fields, current.String())
					current.Reset()
					
					// Process the 'next' byte which follows the closing quote
					if next == ',' {
						startOfField = true
						// Continue to next field
					} else if next == '\n' || next == '\r' {
						// End of record
						if next == '\r' {
							nb, err3 := r.ReadByte()
							if err3 != nil {
								if err3.Error() == "EOF" {
									eofHit = true
								} else {
									return nil, false, err3
								}
							} else if nb != '\n' {
								r.UnreadByte()
							}
						}
						break
					} else {
						return nil, false, fmt.Errorf("invalid character after closing quote")
					}
				}
			} else {
				current.WriteByte(b)
			}
		} else {
			// Not in quotes
			if b == '"' {
				if !startOfField {
					return nil, false, fmt.Errorf("quote inside unquoted field")
				}
				inQuotes = true
				startOfField = false
			} else if b == ',' {
				fields = append(fields, current.String())
				current.Reset()
				startOfField = true
			} else if b == '\n' || b == '\r' {
				if b == '\r' {
					nb, err2 := r.ReadByte()
					if err2 != nil {
						if err2.Error() == "EOF" {
							eofHit = true
						} else {
							return nil, false, err2
						}
					} else if nb != '\n' {
						r.UnreadByte()
					}
				}
				fields = append(fields, current.String())
				current.Reset()
				break
			} else {
				current.WriteByte(b)
				startOfField = false
			}
		}
	}

	// If we exited loop due to EOF, handle the last field if necessary
	if eofHit && !inQuotes {
		// If we were building a field when EOF hit, add it
		// But note: if the last char was a delimiter or newline, current is empty and fields are complete.
		// The loop breaks on newline/comma handling. 
		// If it breaks from the top-level `err != nil` (EOF), then we haven't added the last field.
		if current.Len() > 0 || len(fields) == 0 {
			// If there's content in current builder, it's a field.
			// If fields is empty and current is empty, it's an empty record? 
			// An empty line produces one empty field.
			fields = append(fields, current.String())
			current.Reset()
		}
	} else if eofHit && inQuotes {
		return nil, false, fmt.Errorf("unclosed quote")
	}

	return fields, eofHit, nil
}
