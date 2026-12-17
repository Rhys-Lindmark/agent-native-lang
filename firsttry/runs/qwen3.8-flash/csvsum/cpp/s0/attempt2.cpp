#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <sstream>
#include <algorithm>
#include <cctype>

using namespace std;

// Function to parse a single CSV record from the input string starting at 'pos'.
// Returns true if parsing succeeded and extracted fields.
// Updates 'pos' to point after the consumed record (including the newline).
// If the record is invalid, returns false.
bool parseRecord(const string& input, size_t& pos, vector<string>& out_fields) {
    out_fields.clear();
    size_t len = input.size();
    
    if (pos >= len) return false; // No more data
    
    bool in_quotes = false;
    string current_field;
    bool field_started = false; // To handle empty fields correctly
    
    while (pos < len) {
        char c = input[pos];
        
        if (!in_quotes) {
            if (c == '"') {
                // Start of quoted field. Must be at beginning of field or right after comma?
                // Spec: "A quoted field must start at the beginning of the field"
                // This implies that if we have already started reading characters for this field,
                // encountering a quote is invalid unless it's part of an unquoted field which isn't allowed to contain quotes?
                // Actually, spec says: "A `"` inside an unquoted field ... is invalid."
                // So if we are NOT in quotes, and we see a quote, it MUST be the first character of the field.
                
                if (field_started) {
                    // We already added some chars to current_field, so this quote is inside an unquoted field -> Invalid
                    return false;
                }
                
                in_quotes = true;
                field_started = true; // Mark that we've started this field (even though it's quoted)
                pos++;
            } else if (c == ',') {
                // End of current field
                out_fields.push_back(current_field);
                current_field.clear();
                field_started = false; // Reset for next field
                pos++;
            } else if (c == '\n') {
                // End of record
                out_fields.push_back(current_field);
                pos++; // Consume the newline
                return true;
            } else {
                // Regular character
                current_field += c;
                field_started = true;
                pos++;
            }
        } else {
            // Inside quotes
            if (c == '"') {
                // Check for escaped quote ""
                if (pos + 1 < len && input[pos + 1] == '"') {
                    current_field += '"';
                    pos += 2;
                } else {
                    // Closing quote
                    in_quotes = false;
                    pos++;
                    
                    // After closing quote, must be followed by comma, newline, or EOF
                    if (pos < len) {
                        char next_c = input[pos];
                        if (next_c != ',' && next_c != '\n') {
                            // Invalid: quote not followed by delimiter
                            return false;
                        }
                    }
                    // Note: We do NOT add the quote to current_field, nor consume the delimiter here.
                    // The loop will continue, and the next iteration (still !in_quotes) will handle the delimiter.
                    // Wait, if I just incremented pos past the quote, the next char is either , or \n.
                    // The outer loop continues. Since in_quotes is now false, it will hit the `,` or `\n` case.
                    // That works.
                }
            } else {
                // Any other character inside quotes is literal
                current_field += c;
                pos++;
            }
        }
    }
    
    // End of input reached while parsing a record
    if (in_quotes) {
        // Unclosed quote
        return false;
    }
    
    // Add the last field if there was content or if the record wasn't completely empty before EOF
    // However, if the input ends exactly after a newline, the previous iteration handled it.
    // If we reach here, it means the last record didn't end with a newline.
    // We need to push the last field.
    // But what if the record was empty? E.g., file ends with no newline but had commas?
    // The logic above pushes fields on comma or newline.
    // If we exit loop because pos >= len, we haven't pushed the last field yet unless it ended with comma/newline.
    
    // Let's check: did we just finish a field?
    // If the last thing processed was a comma, we pushed a field and reset current_field.
    // Then pos advanced. If pos >= len, we exit. We should push the empty last field?
    // Example: "a,b," -> fields: "a", "b", "". 
    // In loop:
    // 'a' -> current="a"
    // ',' -> push "a", current="", field_started=false
    // 'b' -> current="b"
    // ',' -> push "b", current="", field_started=false
    // EOF -> exit loop.
    // We need to push the trailing empty field.
    
    // If the record was "a,b", then:
    // 'a' -> current="a"
    // ',' -> push "a", current=""
    // 'b' -> current="b"
    // EOF -> exit loop.
    // We need to push "b".
    
    // So, if we exited due to EOF, we always need to push the current_field IF the record had any content 
    // OR if it's the very first field and we haven't pushed anything?
    // Actually, simpler: if we are at EOF, the current_field represents the last field.
    // But wait, if the input ends with a newline, we returned early.
    // So here, input does NOT end with a newline for this record.
    
    // Is it possible that current_field is empty and we shouldn't push?
    // Only if the record itself was empty? But an empty line is skipped later.
    // Here we are parsing a record. If we have "abc\ndef" (no newline at end), def is a field.
    // If we have "abc,\n", the newline handles it.
    
    // So, push the last accumulated field.
    out_fields.push_back(current_field);
    return true;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string input((istreambuf_iterator<char>(cin)), istreambuf_iterator<char>());
    
    if (input.empty()) {
        cout << "ERR" << endl;
        return 0;
    }

    // 1. Parse the first line: G V
    size_t pos = 0;
    size_t nl_pos = input.find('\n');
    
    string first_line;
    if (nl_pos == string::npos) {
        first_line = input;
        pos = input.size();
    } else {
        first_line = input.substr(0, nl_pos);
        pos = nl_pos + 1;
    }
    
    // Split first_line by space
    // It should be exactly two tokens separated by one space.
    // Spec: "separated by one space".
    // If there are multiple spaces, is it invalid? Usually yes.
    // Let's find the first space.
    size_t space_idx = first_line.find(' ');
    if (space_idx == string::npos || space_idx == 0 || space_idx == first_line.size() - 1) {
        cout << "ERR" << endl;
        return 0;
    }
    
    // Ensure there are no other spaces in the rest? Or just take the rest as V?
    // "G V": names separated by one space.
    // If V contains spaces, it would be ambiguous. Usually column names don't have spaces in these problems, 
    // but let's assume the split is on the FIRST space.
    // However, if there is another space, e.g., "A B C", is that valid? Probably not.
    // Let's check if there are any other spaces.
    if (first_line.find(' ', space_idx + 1) != string::npos) {
        cout << "ERR" << endl;
        return 0;
    }
    
    string G_name = first_line.substr(0, space_idx);
    string V_name = first_line.substr(space_idx + 1);
    
    if (G_name.empty() || V_name.empty()) {
        cout << "ERR" << endl;
        return 0;
    }

    // 2. Parse Header Record
    vector<string> header;
    if (!parseRecord(input, pos, header)) {
        cout << "ERR" << endl;
        return 0;
    }
    
    // Check if header is empty (shouldn't happen if parseRecord worked, but safe)
    if (header.empty()) {
         // An empty line as header? Spec says "Records... A record that is a single empty field (an empty line) is skipped."
         // Does this apply to the header? "The first record is the header."
         // If the header is an empty line, it's skipped? Then where is the header?
         // Likely, if the first parsed record is empty, it's invalid or we skip it and look for next?
         // But the structure is fixed: Line 1: Config. Rest: CSV. First CSV record is Header.
         // If the first CSV record is empty, it's skipped. Then the NEXT one is the header?
         // Or is an empty header invalid?
         // "Header names must be distinct and must include G and V."
         // An empty list cannot include G and V. So it will fail validation anyway.
         // Let's proceed to validation.
    }

    // Validate Header
    int g_idx = -1;
    int v_idx = -1;
    bool has_dupes = false;
    
    for (size_t i = 0; i < header.size(); ++i) {
        if (header[i] == G_name) {
            if (g_idx != -1) has_dupes = true; // Duplicate G name in header?
            g_idx = static_cast<int>(i);
        }
        if (header[i] == V_name) {
            if (v_idx != -1) has_dupes = true; // Duplicate V name in header?
            v_idx = static_cast<int>(i);
        }
    }
    
    // Check for distinctness generally
    // Spec: "Header names must be distinct"
    for (size_t i = 0; i < header.size(); ++i) {
        for (size_t j = i + 1; j < header.size(); ++j) {
            if (header[i] == header[j]) {
                has_dupes = true;
            }
        }
    }

    if (has_dupes || g_idx == -1 || v_idx == -1) {
        cout << "ERR" << endl;
        return 0;
    }

    // 3. Process Data Records
    map<string, long long> sums;
    bool any_data_record = false;
    
    while (pos < input.size()) {
        vector<string> fields;
        if (!parseRecord(input, pos, fields)) {
            cout << "ERR" << endl;
            return 0;
        }
        
        // Skip empty records (single empty field)
        if (fields.size() == 1 && fields[0].empty()) {
            continue;
        }
        
        // Check field count
        if (fields.size() != header.size()) {
            cout << "ERR" << endl;
            return 0;
        }
        
        any_data_record = true;
        
        string group_val = fields[g_idx];
        string val_str = fields[v_idx];
        
        // Validate integer format for V
        // Optional '-', then digits. At least one digit.
        if (val_str.empty()) {
            cout << "ERR" << endl;
            return 0;
        }
        
        size_t start = 0;
        if (val_str[0] == '-') {
            start = 1;
        }
        
        if (start >= val_str.size()) {
            cout << "ERR" << endl;
            return 0;
        }
        
        for (size_t k = start; k < val_str.size(); ++k) {
            if (!isdigit(val_str[k])) {
                cout << "ERR" << endl;
                return 0;
            }
        }
        
        // Convert to long long
        try {
            long long val = stoll(val_str);
            sums[group_val] += val;
        } catch (...) {
            cout << "ERR" << endl;
            return 0;
        }
    }
    
    if (!any_data_record) {
        return 0;
    }
    
    // Output sorted by group value (byte order)
    for (const auto& pair : sums) {
        cout << pair.first << "\t" << pair.second << "\n";
    }
    
    return 0;
}
