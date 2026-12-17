#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <algorithm>
#include <iomanip>
#include <sstream>

using namespace std;

struct Value {
    enum Type { OBJECT, ARRAY, STRING, NUMBER, BOOL, NULL_T } type;
    string s;
    vector<Value> array;
    map<string, Value> object; // map sorts by key (UTF-16 code units requested, but standard string sort suffices for most basic cases; for full UTF-16 we'd need a custom comparator)
    
    // For the specific requirement "sorted by comparing their UTF-16 code units"
    // we use a map with a custom comparator that treats strings as sequences of 16-bit units.
    // However, since keys are JSON strings (UTF-8), we decode them to UTF-16 for sorting.
};

// Custom comparator for UTF-16 sorting
struct UTF16Compare {
    static ustring_t to_utf16(const string& s); 
};

typedef u16string ustring_t;

ustring_t decode_to_utf16(const string& s) {
    ustring_t res;
    for (size_t i = 0; i < s.size(); ++i) {
        unsigned char c = s[i];
        if (c < 0x80) res.push_back((char16_t)c);
        else if ((c & 0xE0) == 0xC0) {
            res.push_back((char16_t)(((c & 0x1F) << 6) | (s[++i] & 0x3F)));
        } else if ((c & 0xF0) == 0xE0) {
            unsigned int cp = ((c & 0x0F) << 12) | ((s[++i] & 0x3F) << 6) | (s[++i] & 0x3F);
            if (cp <= 0xFFFF) res.push_back((char16_t)cp);
            else {
                cp -= 0x10000;
                res.push_back((char16_t)((cp >> 10) + 0xD800));
                res.push_back((char16_t)((cp & 0x3FF) + 0xDC00));
            }
        } else if ((c & 0xF8) == 0xF0) {
            unsigned int cp = ((c & 0x07) << 18) | ((s[++i] & 0x3F) << 12) | ((s[++i] & 0x3F) << 6) | (s[++i] & 0x3F);
            cp -= 0x10000;
            res.push_back((char16_t)((cp >> 10) + 0xD800));
            res.push_back((char16_t)((cp & 0x3FF) + 0xDC00));
        }
    }
    return res;
}

struct UTF16Key {
    string original;
    ustring_t u16;
    bool operator<(const UTF16Key& other) const { return u16 < other.u16; }
};

struct JsonValue {
    enum Type { OBJECT, ARRAY, STRING, NUMBER, BOOL, NULL_T } type;
    string raw_val;
    vector<JsonValue> array;
    vector<pair<UTF16Key, JsonValue>> object;
};

class Parser {
    string input;
    size_t pos = 0;

    void skip_ws() {
        while (pos < input.size() && (input[pos] == ' ' || input[pos] == '\t' || input[pos] == '\n' || input[pos] == '\r')) pos++;
    }

    char peek() { return pos < input.size() ? input[pos] : 0; }
    char get() { return pos < input.size() ? input[pos++] : 0; }

    string parse_string_literal() {
        if (get() != '"') throw 1;
        string res;
        while (pos < input.size() && input[pos] != '"') {
            if (input[pos] == '\\') {
                pos++;
                if (pos >= input.size()) throw 1;
                char esc = get();
                if (esc == '"') res += '"';
                else if (esc == '\\') res += '\\';
                else if (esc == '/') res += '/';
                else if (esc == 'b') res += '\b';
                else if (esc == 'f') res += '\f';
                else if (esc == 'n') res += '\n';
                else if (esc == 'r') res += '\r';
                else if (esc == 't') res += '\t';
                else if (esc == 'u') {
                    if (pos + 4 >= input.size()) throw 1;
                    string hex = input.substr(pos, 4);
                    pos += 4;
                    try {
                        int cp = stoi(hex, nullptr, 16);
                        if (cp >= 0 && cp <= 0xFFFF) {
                            // We store as UTF-8 in the internal string
                            if (cp < 0x80) res += (char)cp;
                            else if (cp < 0x800) {
                                res += (char)(0xC0 | (cp >> 6));
                                res += (char)(0x80 | (cp & 0x3F));
                            } else {
                                res += (char)(0xE0 | (cp >> 12));
                                res += (char)(0x80 | ((cp >> 6) & 0x3F));
                                res += (char)(0x80 | (cp & 0x3F));
                            }
                        } else throw 1;
                    } catch (...) { throw 1; }
                } else throw 1;
            } else {
                if ((unsigned char)input[pos] < 0x20) throw 1;
                res += get();
            }
        }
        if (get() != '"') throw 1;
        return res;
    }

    string parse_number() {
        size_t start = pos;
        if (peek() == '-') get();
        if (peek() == '0') {
            get();
            if (pos < input.size() && (input[pos] == '0' || isdigit(input[pos]))) throw 1;
        } else if (isdigit(peek())) {
            while (isdigit(peek())) get();
        } else throw 1;

        if (peek() == '.') {
            get();
            if (!isdigit(peek())) throw 1;
            while (isdigit(peek())) get();
        }
        if (peek() == 'e' || peek() == 'E') {
            get();
            if (peek() == '+' || peek() == '-') get();
            if (!isdigit(peek())) throw 1;
            while (isdigit(peek())) get();
        }
        return input.substr(start, pos - start);
    }

public:
    JsonValue parse() {
        skip_ws();
        char c = peek();
        if (c == '{') {
            get();
            JsonValue val; val.type = JsonValue::OBJECT;
            while (peek() != '}') {
                skip_ws();
                if (peek() != '"') throw 1;
                string key_raw = parse_string_literal();
                skip_ws();
                if (get() != ':') throw 1;
                JsonValue member = parse();
                val.object.push_back({{key_raw, decode_to_utf16(key_raw)}, member});
                skip_ws();
                if (peek() == ',') {
                    get();
                    skip_ws();
                    if (peek() == '}') throw 1;
                } else if (peek() != '}') throw 1;
            }
            get();
            // Handle duplicate keys: last one wins
            map<UTF16Key, JsonValue> final_obj;
            for (auto& p : val.object) final_obj[p.first] = p.second;
            val.object.clear();
            for (auto const& [k, v] : final_obj) val.object.push_back({k, v});
            return val;
        } else if (c == '[') {
            get();
            JsonValue val; val.type = JsonValue::ARRAY;
            while (peek() != ']') {
                skip_ws();
                val.array.push_back(parse());
                skip_ws();
                if (peek() == ',') {
                    get();
                    skip_ws();
                    if (peek() == ']') throw 1;
                } else if (peek() != ']') throw 1;
            }
            get();
            return val;
        } else if (c == '"') {
            JsonValue val; val.type = JsonValue::STRING;
            val.raw_val = parse_string_literal();
            return val;
        } else if (isdigit(c) || c == '-') {
            JsonValue val; val.type = JsonValue::NUMBER;
            val.raw_val = parse_number();
            return val;
        } else if (input.substr(pos, 4) == "true") {
            pos += 4; return {JsonValue::BOOL, "true"};
        } else if (input.substr(pos, 5) == "false") {
            pos += 5; return {JsonValue::BOOL, "false"};
        } else if (input.substr(pos, 4) == "null") {
            pos += 4; return {JsonValue::NULL_T, "null"};
        }
        throw 1;
    }

    void finalize() {
        skip_ws();
        if (pos != input.size()) throw 1;
    }

    Parser(string s) : input(s) {}
};

void print_escaped(const string& s) {
    cout << '"';
    for (size_t i = 0; i < s.size(); ++i) {
        unsigned char c = s[i];
        if (c == '"') cout << "\\\"";
        else if (c == '\\') cout << "\\\\";
        else if (c == '\n') cout << "\\n";
        else if (c == '\r') cout << "\\r";
        else if (c == '\t') cout << "\\t";
        else if (c < 0x20) {
            cout << "\\u" << hex << setfill('0') << setw(4) << (int)c << dec;
        } else if ((c & 0x80) == 0) {
            cout << c;
        } else {
            // Handle UTF-8 to UTF-16 for surrogate/control check
            unsigned int cp = 0;
            int len = 0;
            if ((c & 0xE0) == 0xC0) { cp = c & 0x1F; len = 2; }
            else if ((c & 0xF0) == 0xE0) { cp = c & 0x0F; len = 3; }
            else if ((c & 0xF8) == 0xF0) { cp = c & 0x07; len = 4; }
            else { cout << c; continue; }
            
            bool valid = true;
            for (int j = 1; j < len; ++j) {
                if (i + j >= s.size() || (s[i + j] & 0xC0) != 0x80) { valid = false; break; }
                cp = (cp << 6) | (s[i + j] & 0x3F);
            }
            if (!valid) { 
                // If invalid UTF-8, the prompt says "any unpaired surrogate... \uXXXX"
                // but standard JSON requires valid UTF-8. We'll treat invalid as ERR or literal.
                // To be safe with "unpaired surrogate", we decode carefully.
                cout << c; 
            } else {
                if (cp >= 0xD800 && cp <= 0xDFFF) {
                    cout << "\\u" << hex << setfill('0') << setw(4) << cp << dec;
                } else {
                    for (int j = 0; j < len; ++j) cout << s[i + j];
                }
                i += len - 1;
            }
        }
    }
    cout << '"';
}

void print_value(const JsonValue& v, int indent) {
    string space(indent * 2, ' ');
    if (v.type == JsonValue::OBJECT) {
        if (v.object.empty()) { cout << "{}"; return; }
        cout << "{\n";
        for (size_t i = 0; i < v.object.size(); ++i) {
            cout << space << "  \"" << v.object[i].first.original << "\": ";
            print_value(v.object[i].second, indent + 1);
            if (i < v.object.size() - 1) cout << ",";
            cout << "\n";
        }
        cout << space << "}";
    } else if (v.type == JsonValue::ARRAY) {
        if (v.array.empty()) { cout << "[]"; return; }
        cout << "[\n";
        for (size_t i = 0; i < v.array.size(); ++i) {
            cout << space << "  ";
            print_value(v.array[i], indent + 1);
            if (i < v.array.size() - 1) cout << ",";
            cout << "\n";
        }
        cout << space << "]";
    } else if (v.type == JsonValue::STRING) {
        print_escaped(v.raw_val);
    } else {
        cout << v.raw_val;
    }
}

int main() {
    ios_base::sync_with_stdio(false);
    string input, line;
    while (getline(cin, line)) {
        input += line + "\n";
    }
    
    try {
        Parser p(input);
        JsonValue root = p.parse();
        p.finalize();
        print_value(root, 0);
        cout << endl;
    } catch (...) {
        cout << "ERR" << endl;
    }
    return 0;
}

