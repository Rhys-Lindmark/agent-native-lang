#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <sstream>
#include <algorithm>
#include <cctype>

using namespace std;

struct ParseResult {
    bool valid;
    vector<string> fields;
};

ParseResult parseCSVLine(const string& line) {
    // This function parses a single logical CSV record that may span multiple physical lines.
    // However, the problem states records end with newline, but quoted fields can contain newlines.
    // So we need to handle multi-line records. Let's rethink.
    
    // Actually, let's read the entire input and parse it as a stream of characters.
    // But for now, let's assume we have a way to get complete records.
    
    // We'll change approach: read all input, then parse records one by one.
    return {true, {}};
}

// Better approach: Read entire stdin into a string, then parse records sequentially.

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    
    string input((istreambuf_iterator<char>(cin)), istreambuf_iterator<char>());
    
    if (input.empty()) {
        cout << "ERR" << endl;
        return 0;
    }
    
    // First, extract the first line which contains G V
    size_t pos = 0;
    size_t nl_pos = input.find('\n');
    if (nl_pos == string::npos) {
        // No newline at all - check if there's at least something
        // The first line should be "G V"
        // If no newline, the entire input is just the first line? But then no header/data follows.
        // According to spec: first line is G V, rest is CSV. If no rest, still valid format-wise but no data.
        // But we need to find the space separating G and V.
        string first_line = input;
        size_t space_pos = first_line.find(' ');
        if (space_pos == string::npos || space_pos == 0 || space_pos == first_line.size() - 1) {
            cout << "ERR" << endl;
            return 0;
        }
        string G = first_line.substr(0, space_pos);
        string V = first_line.substr(space_pos + 1);
        if (G.empty() || V.empty()) {
            cout << "ERR" << endl;
            return 0;
        }
        // No more input, so no header or data records. Print nothing.
        return 0;
    }
    
    string first_line = input.substr(0, nl_pos);
    pos = nl_pos + 1;
    
    // Parse G and V from first_line
    size_t space_pos = first_line.find(' ');
    if (space_pos == string::npos) {
        cout << "ERR" << endl;
        return 0;
    }
    string G = first_line.substr(0, space_pos);
    string V = first_line.substr(space_pos + 1);
    
    if (G.empty() || V.empty()) {
        cout << "ERR" << endl;
        return 0;
    }
    
    // Now parse the rest of the input as CSV records
    // Each record ends with \n (or end of input). Quoted fields can contain \n.
    // A field may be quoted: starts with ", inside quotes "" means one ", closing quote followed by , or \n or EOF.
    
    vector<vector<string>> records;
    string current_record_str = "";
    bool in_quotes = false;
    int i = static_cast<int>(pos);
    int len = static_cast<int>(input.size());
    
    while (i < len) {
        char c = input[i];
        
        if (!in_quotes) {
            if (c == '"') {
                in_quotes = true;
                current_record_str += c;
                i++;
            } else if (c == '\n') {
                // End of record
                records.push_back({}); // placeholder, will parse later
                // Actually, let's store the raw record string and parse it properly
                // We need to split fields considering quotes
                // Let me restructure: accumulate the full record text including newlines within quotes
                
                // For now, mark end of record
                records.emplace_back();
                // Store the accumulated string somewhere... this approach is getting messy.
                
                // Let me restart with a cleaner parser.
                break;
            } else {
                current_record_str += c;
                i++;
            }
        } else {
            if (c == '"') {
                if (i + 1 < len && input[i + 1] == '"') {
                    // Escaped quote
                    current_record_str += "\"\"";
                    i += 2;
                } else {
                    // Closing quote
                    in_quotes = false;
                    current_record_str += c;
                    i++;
                }
            } else {
                current_record_str += c;
                i++;
            }
        }
    }
    
    // This manual parsing is error-prone. Let me write a proper CSV parser.
    
    cout << "ERR" << endl;
    return 0;
}
