#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <cstdint>
#include <cctype>

using namespace std;

struct Parser {
    string s;
    size_t pos = 0;
    bool ok = true;
    
    bool eof() const { return pos >= s.size(); }
    char peek() const { return pos < s.size() ? s[pos] : '\0'; }
    char get() { return pos < s.size() ? s[pos++] : '\0'; }
    
    // Parse one record. Returns false on EOF (no record). Sets ok=false on parse error.
    // Returns true if a record was parsed (possibly empty record -> fields = [""]).
    bool parseRecord(vector<string>& fields) {
        fields.clear();
        if (eof()) return false;
        
        // Empty line: single empty field
        if (peek() == '\n') {
            get();
            fields.push_back("");
            return true;
        }
        
        string field;
        while (true) {
            field.clear();
            if (peek() == '"') {
                // quoted field
                get(); // consume opening quote
                bool closed = false;
                while (!eof()) {
                    char c = get();
                    if (c == '"') {
                        if (peek() == '"') {
                            get();
                            field.push_back('"');
                        } else {
                            closed = true;
                            break;
                        }
                    } else {
                        field.push_back(c);
                    }
                }
                if (!closed) { ok = false; return true; }
                // after closing quote, must be comma, newline, or EOF
                char c = peek();
                if (!(c == ',' || c == '\n' || c == '\0')) { ok = false; return true; }
            } else {
                // unquoted field
                while (!eof()) {
                    char c = peek();
                    if (c == ',') break;
                    if (c == '\n') break;
                    if (c == '"') { ok = false; return true; }
                    field.push_back(c);
                    get();
                }
            }
            fields.push_back(field);
            char c = peek();
            if (c == ',') {
                get();
                continue;
            } else if (c == '\n') {
                get();
                return true;
            } else if (c == '\0') {
                return true;
            } else {
                // shouldn't happen
                ok = false;
                return true;
            }
        }
    }
};

static bool parseInteger(const string& v, int64_t& out) {
    if (v.empty()) return false;
    size_t i = 0;
    bool neg = false;
    if (v[0] == '-') { neg = true; i = 1; if (i >= v.size()) return false; }
    int64_t val = 0;
    for (; i < v.size(); i++) {
        char c = v[i];
        if (c < '0' || c > '9') return false;
        int d = c - '0';
        if (val > (INT64_MAX - d) / 10) return false;
        val = val * 10 + d;
    }
    out = neg ? -val : val;
    return true;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    
    // Read all of stdin
    string input;
    {
        char buf[65536];
        while (cin.read(buf, sizeof(buf)) || cin.gcount() > 0) {
            input.append(buf, cin.gcount());
        }
    }
    
    // Parse first line: "G V"
    size_t nl = input.find('\n');
    string firstLine = (nl == string::npos) ? input : input.substr(0, nl);
    size_t restStart = (nl == string::npos) ? input.size() : nl + 1;
    
    // firstLine must be "G V"
    size_t sp = firstLine.find(' ');
    if (sp == string::npos) { cout << "ERR\n"; return 0; }
    // exactly one space
    if (firstLine.find(' ', sp + 1) != string::npos) { cout << "ERR\n"; return 0; }
    string G = firstLine.substr(0, sp);
    string V = firstLine.substr(sp + 1);
    if (G.empty() || V.empty()) { cout << "ERR\n"; return 0; }
    
    Parser p;
    p.s = input.substr(restStart);
    
    vector<string> header;
    if (!p.parseRecord(header)) {
        // No header -> invalid? Header required. If no records at all, invalid.
        cout << "ERR\n";
        return 0;
    }
    if (!p.ok) { cout << "ERR\n"; return 0; }
    
    // Header must be distinct and include G and V
    {
        map<string, int> seen;
        for (auto& h : header) {
            if (seen.count(h)) { cout << "ERR\n"; return 0; }
            seen[h] = 1;
        }
        if (!seen.count(G) || !seen.count(V)) { cout << "ERR\n"; return 0; }
    }
    
    int gIdx = -1, vIdx = -1;
    for (size_t i = 0; i < header.size(); i++) {
        if (header[i] == G) gIdx = (int)i;
        if (header[i] == V) vIdx = (int)i;
    }
    
    size_t ncols = header.size();
    
    map<string, int64_t> sums;
    bool hasData = false;
    
    vector<string> fields;
    while (true) {
        if (!p.parseRecord(fields)) break;
        if (!p.ok) { cout << "ERR\n"; return 0; }
        
        // Skip empty line record (single empty field)
        if (fields.size() == 1 && fields[0].empty()) {
            continue;
        }
        
        if (fields.size() != ncols) { cout << "ERR\n"; return 0; }
        
        int64_t val;
        if (!parseInteger(fields[vIdx], val)) { cout << "ERR\n"; return 0; }
        
        hasData = true;
        auto it = sums.find(fields[gIdx]);
        if (it == sums.end()) {
            sums[fields[gIdx]] = val;
        } else {
            // overflow check
            int64_t a = it->second;
            if ((val > 0 && a > INT64_MAX - val) || (val < 0 && a < INT64_MIN - val)) {
                cout << "ERR\n"; return 0;
            }
            it->second = a + val;
        }
    }
    
    if (!hasData) {
        // Print nothing
        return 0;
    }
    
    for (auto& kv : sums) {
        cout << kv.first << '\t' << kv.second << '\n';
    }
    
    return 0;
}
