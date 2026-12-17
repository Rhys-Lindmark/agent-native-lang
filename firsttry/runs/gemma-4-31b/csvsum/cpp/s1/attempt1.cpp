#include <iostream>
#include <string>
#include <vector>
#include <sstream>
#include <map>

using namespace std;

/**
 * CSV Parser that handles:
 * - Quoted fields ("...")
 * - Escaped quotes ("")
 * - Newlines inside quotes
 * - Correct field counts
 */
class CSVParser {
    string buffer;
    size_t pos = 0;

    char peek() { return pos < buffer.size() ? buffer[pos] : 0; }
    char get() { return pos < buffer.size() ? buffer[pos++] : 0; }

public:
    bool read_record(vector<string>& record) {
        record.clear();
        if (pos >= buffer.size()) {
            // If we are at the end and the buffer is empty, we might be done.
            // However, we need to check if there's a trailing newline or just EOF.
            if (pos == 0 && buffer.empty()) return false; 
        }

        bool field_started = false;
        string current_field;
        bool in_quotes = false;

        while (true) {
            if (pos >= buffer.size()) {
                // Need more data from stdin to determine if record is finished
                if (!fill_buffer()) {
                    if (pos >= buffer.size()) break;
                }
            }

            char c = peek();

            if (in_quotes) {
                get();
                if (c == '"') {
                    if (peek() == '"') {
                        get(); // consume second quote
                        current_field += '"';
                    } else {
                        in_quotes = false;
                    }
                } else {
                    current_field += c;
                }
            } else {
                if (c == '"') {
                    if (!field_started) {
                        in_quotes = true;
                        get();
                    } else {
                        // Quote inside unquoted field is invalid
                        return false; 
                    }
                } else if (c == ',') {
                    get();
                    record.push_back(current_field);
                    current_field.clear();
                    field_started = false;
                } else if (c == '\n') {
                    get();
                    record.push_back(current_field);
                    return true;
                } else if (c == '\r') {
                    get();
                    if (peek() == '\n') get();
                    record.push_back(current_field);
                    return true;
                } else if (c == 0) {
                    // EOF
                    get();
                    record.push_back(current_field);
                    return true;
                } else {
                    current_field += get();
                    field_started = true;
                }
            }
        }
        return false;
    }

    bool fill_buffer() {
        string chunk;
        char c;
        while (cin.get(c)) {
            chunk += c;
            if (chunk.size() > 10000) break;
        }
        buffer += chunk;
        pos = 0; // Reset pos to start of combined buffer if needed, but here we just append.
        // To properly handle streaming, we should track offset.
        // Simplified for this task: read all to string if possible, or use a sliding window.
        return !chunk.empty();
    }

    // Refined approach: Read the entire input since CSVs for these tasks usually fit in memory.
    void load_all() {
        string line;
        char c;
        while (cin.get(c)) buffer += c;
    }

    void reset_pos() { pos = 0; }
};

// Since the CSV can have newlines in quotes, we can't use getline.
// Let's use a manual pointer over the whole input string.
bool parse_csv_line(const string& data, size_t& pos, vector<string>& fields) {
    fields.clear();
    if (pos >= data.size()) return false;

    bool field_started = false;
    string current;
    bool in_quotes = false;

    while (pos < data.size()) {
        char c = data[pos];
        if (in_quotes) {
            if (c == '"') {
                if (pos + 1 < data.size() && data[pos + 1] == '"') {
                    current += '"';
                    pos += 2;
                } else {
                    in_quotes = false;
                    pos++;
                    // Closing quote must be followed by comma, newline or EOF
                    if (pos < data.size() && data[pos] != ',' && data[pos] != '\n' && data[pos] != '\r') {
                        return false; // Invalid
                    }
                }
            } else {
                current += c;
                pos++;
            }
        } else {
            if (c == '"') {
                if (!field_started) {
                    in_quotes = true;
                    pos++;
                } else {
                    return false; // Quote in unquoted field
                }
            } else if (c == ',') {
                fields.push_back(current);
                current.clear();
                field_started = false;
                pos++;
            } else if (c == '\n') {
                fields.push_back(current);
                pos++;
                return true;
            } else if (c == '\r') {
                fields.push_back(current);
                pos++;
                if (pos < data.size() && data[pos] == '\n') pos++;
                return true;
            } else {
                current += c;
                field_started = true;
                pos++;
            }
        }
    }
    if (in_quotes) return false; // Unclosed quote
    fields.push_back(current);
    return true;
}

bool is_integer(const string& s) {
    if (s.empty()) return false;
    size_t i = 0;
    if (s[i] == '-') {
        i++;
        if (i == s.size()) return false;
    }
    for (; i < s.size(); ++i) if (!isdigit(s[i])) return false;
    return true;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    string g_name, v_name;
    if (!(cin >> g_name >> v_name)) return 0;

    string data;
    char c;
    cin.get(); // consume the space/newline after v_name
    while (cin.get(c)) data += c;

    size_t pos = 0;
    vector<string> header;
    if (!parse_csv_line(data, pos, header)) {
        if (data.empty() || (data.size() == 1 && data[0] == '\n')) {
            // Handle case where header might be missing or empty
        }
        if (header.empty()) { cout << "ERR" << endl; return 0; }
    }

    int g_idx = -1, v_idx = -1;
    for (int i = 0; i < (int)header.size(); ++i) {
        if (header[i] == g_name) {
            if (g_idx != -1) { cout << "ERR" << endl; return 0; }
            g_idx = i;
        }
        if (header[i] == v_name) {
            if (v_idx != -1) { cout << "ERR" << endl; return 0; }
            v_idx = i;
        }
    }

    if (g_idx == -1 || v_idx == -1) { cout << "ERR" << endl; return 0; }

    map<string, long long> sums;
    bool has_data = false;

    while (pos < data.size()) {
        vector<string> row;
        if (!parse_csv_line(data, pos, row)) {
            cout << "ERR" << endl; return 0;
        }
        if (row.size() == 1 && row[0].empty()) continue; // Skip empty records
        if (row.size() != header.size()) { cout << "ERR" << endl; return 0; }
        
        if (!is_integer(row[v_idx])) { cout << "ERR" << endl; return 0; }
        
        sums[row[g_idx]] += stoll(row[v_idx]);
        has_data = true;
    }

    if (has_data) {
        for (auto const& [group, val] : sums) {
            cout << group << "\t" << val << "\n";
        }
    }

    return 0;
}

