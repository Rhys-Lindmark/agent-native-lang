#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <cctype>
#include <algorithm>

using namespace std;

// Parse a single CSV field from the input string starting at position pos.
// Returns true if parsing succeeded, false otherwise.
// On success, 'field' contains the parsed value and 'pos' is advanced past the field (and optionally the comma).
bool parseField(const string& line, size_t& pos, string& field) {
    field.clear();
    
    if (pos >= line.size()) {
        // End of line: empty field
        return true;
    }
    
    char c = line[pos];
    
    if (c == '"') {
        // Quoted field
        pos++; // skip opening quote
        while (true) {
            if (pos >= line.size()) {
                // Unclosed quote
                return false;
            }
            c = line[pos];
            if (c == '"') {
                pos++; // skip this quote
                if (pos >= line.size()) {
                    // Closing quote at end of line - valid
                    break;
                }
                c = line[pos];
                if (c == '"') {
                    // Escaped quote "" -> literal "
                    field += '"';
                    pos++;
                } else if (c == ',' || c == '\n' || c == '\r') {
                    // End of quoted field
                    break;
                } else {
                    // Invalid character after closing quote in unquoted context? 
                    // Actually per spec: "A quoted field must start at the beginning of the field and the closing quote must be followed by a comma, a newline or the end of input."
                    // So anything else is invalid.
                    return false;
                }
            } else {
                // Regular character inside quotes
                field += c;
                pos++;
            }
        }
        // After breaking out, pos should be at the delimiter (comma/newline/EOF) or one past end
        // We don't consume the delimiter here; caller handles it.
        return true;
    } else {
        // Unquoted field
        while (pos < line.size() && line[pos] != ',' && line[pos] != '\n' && line[pos] != '\r') {
            if (line[pos] == '"') {
                // A " inside an unquoted field is invalid
                return false;
            }
            field += line[pos];
            pos++;
        }
        return true;
    }
}

// Split a CSV record into fields. The record may contain newlines inside quoted fields.
// This function assumes we're reading the entire input as a string first, or we need to handle multi-line records.
// For simplicity, let's read all input first and then parse records.

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    
    string input;
    input.assign(istreambuf_iterator<char>(cin), istreambuf_iterator<char>());
    
    // First, extract the first line: G V
    size_t firstNewline = input.find('\n');
    if (firstNewline == string::npos) {
        cout << "ERR" << endl;
        return 0;
    }
    
    string firstLine = input.substr(0, firstNewline);
    // Remove trailing \r if present
    if (!firstLine.empty() && firstLine.back() == '\r') {
        firstLine.pop_back();
    }
    
    // Parse G and V from first line (separated by one space)
    size_t spacePos = firstLine.find(' ');
    if (spacePos == string::npos) {
        cout << "ERR" << endl;
        return 0;
    }
    
    string G_name = firstLine.substr(0, spacePos);
    string V_name = firstLine.substr(spacePos + 1);
    
    // Check that V_name doesn't have extra spaces (spec says separated by one space, so rest is V name)
    // But what if there are multiple spaces? Spec says "separated by one space". Let's assume exactly one.
    // If V_name has spaces, it might be invalid, but let's just take everything after the first space.
    
    // Now parse the CSV part starting from after the first newline
    size_t csvStart = firstNewline + 1;
    if (csvStart > input.size()) {
        csvStart = input.size();
    }
    
    string csvData = input.substr(csvStart);
    
    // We need to parse CSV records. Records end with \n, but quoted fields can contain \n.
    // We'll iterate through csvData and split into records properly.
    
    vector<string> records;
    size_t pos = 0;
    size_t len = csvData.size();
    
    while (pos <= len) {
        string record;
        bool inQuotes = false;
        size_t recStart = pos;
        
        while (pos < len) {
            char c = csvData[pos];
            if (c == '"') {
                inQuotes = !inQuotes;
                record += c;
                pos++;
            } else if (c == '\n' && !inQuotes) {
                // End of record
                pos++; // skip the newline
                break;
            } else {
                record += c;
                pos++;
            }
        }
        
        // Handle case where last record doesn't end with newline
        if (pos >= len && recStart < len) {
            // We've consumed the rest
            // record already contains everything from recStart to len
        }
        
        // Remove trailing \r if present (for Windows-style line endings)
        if (!record.empty() && record.back() == '\r') {
            record.pop_back();
        }
        
        // Skip empty lines (a record that is a single empty field)
        // An empty line means record is empty string
        if (record.empty()) {
            continue;
        }
        
        records.push_back(record);
        
        if (pos >= len && recStart >= len) {
            break;
        }
    }
    
    // Need at least header + possibly data
    if (records.empty()) {
        // No CSV records at all? But we had the first line. 
        // The task says "The rest of stdin is CSV text". If there's nothing after the first line, no header.
        cout << "ERR" << endl;
        return 0;
    }
    
    // First record is header
    string headerRecord = records[0];
    
    // Parse header fields
    vector<string> headers;
    size_t hpos = 0;
    while (hpos <= headerRecord.size()) {
        string field;
        if (!parseField(headerRecord, hpos, field)) {
            cout << "ERR" << endl;
            return 0;
        }
        headers.push_back(field);
        
        if (hpos >= headerRecord.size()) {
            break;
        }
        
        if (headerRecord[hpos] == ',') {
            hpos++; // skip comma
        } else {
            // Should not happen if parseField worked correctly
            break;
        }
    }
    
    // Check distinctness of header names
    for (size_t i = 0; i < headers.size(); i++) {
        for (size_t j = i + 1; j < headers.size(); j++) {
            if (headers[i] == headers[j]) {
                cout << "ERR" << endl;
                return 0;
            }
        }
    }
    
    // Find indices of G and V columns
    int gIdx = -1, vIdx = -1;
    for (size_t i = 0; i < headers.size(); i++) {
        if (headers[i] == G_name) gIdx = i;
        if (headers[i] == V_name) vIdx = i;
    }
    
    if (gIdx == -1 || vIdx == -1) {
        cout << "ERR" << endl;
        return 0;
    }
    
    // Process data records
    map<string, long long> sums;
    
    for (size_t r = 1; r < records.size(); r++) {
        const string& rec = records[r];
        
        // Parse fields
        vector<string> fields;
        size_t fpos = 0;
        while (fpos <= rec.size()) {
            string field;
            if (!parseField(rec, fpos, field)) {
                cout << "ERR" << endl;
                return 0;
            }
            fields.push_back(field);
            
            if (fpos >= rec.size()) {
                break;
            }
            
            if (rec[fpos] == ',') {
                fpos++; // skip comma
            } else {
                break;
            }
        }
        
        // Check field count matches header
        if (fields.size() != headers.size()) {
            cout << "ERR" << endl;
            return 0;
        }
        
        // Validate and parse V field as integer
        const string& vStr = fields[vIdx];
        
        // Must be optional '-' then digits, non-empty
        if (vStr.empty()) {
            cout << "ERR" << endl;
            return 0;
        }
        
        size_t idx = 0;
        bool negative = false;
        if (vStr[idx] == '-') {
            negative = true;
            idx++;
        }
        
        if (idx >= vStr.size()) {
            // Just "-" with no digits
            cout << "ERR" << endl;
            return 0;
        }
        
        long long val = 0;
        for (; idx < vStr.size(); idx++) {
            char c = vStr[idx];
            if (!isdigit(static_cast<unsigned char>(c))) {
                cout << "ERR" << endl;
                return 0;
            }
            val = val * 10 + (c - '0');
        }
        
        if (negative) {
            val = -val;
        }
        
        const string& groupVal = fields[gIdx];
        sums[groupVal] += val;
    }
    
    // Output results sorted by group value in ascending byte order
    // std::map already sorts by key using operator< which is lexicographic (byte order for strings)
    for (const auto& [group, sum] : sums) {
        cout << group << "\t" << sum << "\n";
    }
    
    return 0;
}
