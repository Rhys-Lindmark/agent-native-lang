#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <algorithm>
#include <iomanip>

using namespace std;

struct Value {
    enum Type { OBJECT, ARRAY, STRING, NUMBER, BOOLEAN, NULLPT } type;
    string raw_num;
    u16string str_val;
    vector<Value> array_val;
    map<u16string, Value> object_val;
};

class Parser {
    string input;
    size_t pos = 0;

    void skip_ws() {
        while (pos < input.size() && (input[pos] == ' ' || input[pos] == '\t' || input[pos] == '\n' || input[pos] == '\r'))
            pos++;
    }

    void error() { cout << "ERR" << endl; exit(0); }
    char peek() { return pos < input.size() ? input[pos] : 0; }
    char get() { return pos < input.size() ? input[pos++] : 0; }

    u16string parse_string() {
        if (get() != '"') error();
        u16string res;
        while (pos < input.size()) {
            unsigned char c = get();
            if (c == '"') return res;
            if (c == '\\') {
                char esc = get();
                if (esc == '"') res += u'"'; else if (esc == '\\') res += u'\\';
                else if (esc == '/') res += u'/'; else if (esc == 'b') res += u'\b';
                else if (esc == 'f') res += u'\f'; else if (esc == 'n') res += u'\n';
                else if (esc == 'r') res += u'\r'; else if (esc == 't') res += u'\t';
                else if (esc == 'u') {
                    string h1 = "";
                    for(int i=0; i<4; ++i) { char x = get(); if(!isxdigit(x)) error(); h1 += x; }
                    uint32_t cp = stoi(h1, nullptr, 16);
                    if (cp >= 0xD800 && cp <= 0xDBFF) {
                        if (get() != '\\' || get() != 'u') error();
                        string h2 = "";
                        for(int i=0; i<4; ++i) { char x = get(); if(!isxdigit(x)) error(); h2 += x; }
                        uint32_t low = stoi(h2, nullptr, 16);
                        if (low < 0xDC00 || low > 0xDFFF) error();
                        cp = 0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00);
                    }
                    if (cp < 0x10000) res += (char16_t)cp;
                    else { res += (char16_t)((cp - 0x10000) / 0x400 + 0xD800); res += (char16_t)((cp - 0x10000) % 0x400 + 0xDC00); }
                } else error();
            } else {
                if (c < 0x20) error();
                if (c < 0x80) res += (char16_t)c;
                else {
                    uint32_t cp;
                    if ((c & 0xE0) == 0xC0) { cp = (c & 0x1F) << 6; cp |= (get() & 0x3F); }
                    else if ((c & 0xF0) == 0xE0) { cp = (c & 0x0F) << 12; cp |= (get() & 0x3F) << 6; cp |= (get() & 0x3F); }
                    else if ((c & 0xF8) == 0xF0) { cp = (c & 0x07) << 18; cp |= (get() & 0x3F) << 12; cp |= (get() & 0x3F) << 6; cp |= (get() & 0x3F); }
                    else error();
                    if (cp < 0x10000) res += (char16_t)cp;
                    else { res += (char16_t)((cp - 0x10000) / 0x400 + 0xD800); res += (char16_t)((cp - 0x10000) % 0x400 + 0xDC00); }
                }
            }
        }
        error();
    }

    Value parse_value() {
        skip_ws();
        char c = peek();
        if (c == '{') {
            Value v; v.type = Value::OBJECT; get();
            skip_ws(); if (peek() == '}') { get(); return v; }
            while (true) {
                skip_ws(); u16string k = parse_string(); skip_ws();
                if (get() != ':') error();
                v.object_val[k] = parse_value();
                skip_ws(); if (peek() == '}') { get(); break; }
                if (get() != ',') error();
            }
            return v;
        } else if (c == '[') {
            Value v; v.type = Value::ARRAY; get();
            skip_ws(); if (peek() == ']') { get(); return v; }
            while (true) {
                v.array_val.push_back(parse_value());
                skip_ws(); if (peek() == ']') { get(); break; }
                if (get() != ',') error();
            }
            return v;
        } else if (c == '"') {
            Value v; v.type = Value::STRING; v.str_val = parse_string(); return v;
        } else if (isdigit(c) || c == '-') {
            Value v; v.type = Value::NUMBER;
            string n;
            if (c == '-') n += get();
            if (isdigit(peek())) {
                if (peek() == '0' && isdigit(input[pos+1])) error();
                while (isdigit(peek())) n += get();
                if (peek() == '.') {
                    n += get();
                    if (!isdigit(peek())) error();
                    while (isdigit(peek())) n += get();
                }
                if (peek() == 'e' || peek() == 'E') {
                    n += get();
                    if (peek() == '+' || peek() == '-') n += get();
                    if (!isdigit(peek())) error();
                    while (isdigit(peek())) n += get();
                }
            } else if (peek() == '0') error(); // should be handled by isdigit
            v.raw_num = n; return v;
        } else if (c == 't') {
            get(); if (input.substr(pos, 3) != "rue") error(); pos += 3;
            return {Value::BOOLEAN, "", u"", {}, {}};
        } else if (c == 'f') {
            get(); if (input.substr(pos, 4) != "alse") error(); pos += 4;
            return {Value::BOOLEAN, "", u"", {}, {}}; // Need to distinguish true/false
        } else if (c == 'n') {
            get(); if (input.substr(pos, 3) != "ull") error(); pos += 3;
            return {Value::NULLPT, "", u"", {}, {}};
        }
        error();
    }

public:
    Value parse(string s) {
        input = s;
        Value v = parse_value();
        skip_ws();
        if (pos != input.size()) error();
        return v;
    }
};

// Special handling for Boolean type
struct ValueFix {
    enum Type { OBJECT, ARRAY, STRING, NUMBER, BOOLEAN, NULLPT } type;
    bool bool_val;
    string raw_num;
    u16string str_val;
    vector<ValueFix> array_val;
    map<u16string, ValueFix> object_val;
};

// To avoid duplication, I'll rewrite the parse_value to use ValueFix
// and the printing logic.

void print_value(const ValueFix& v, int indent) {
    if (v.type == ValueFix::STRING) {
        cout << '"';
        for (size_t i = 0; i < v.str_val.size(); ++i) {
            char16_t c = v.str_val[i];
            if (c >= 0xD800 && c <= 0xDBFF && i + 1 < v.str_val.size()) {
                char16_t next = v.str_val[i+1];
                if (next >= 0xDC00 && next <= 0xDFFF) {
                    uint32_t cp = 0x10000 + ((c - 0xD800) << 10) + (next - 0xDC00);
                    if (cp < 0x80) cout << (char)cp;
                    else if (cp < 0x800) { cout << (char)(0xC0 | (cp >> 6)); cout << (char)(0x80 | (cp & 0x3F)); }
                    else if (cp < 0x10000) { cout << (char)(0xE0 | (cp >> 12)); cout << (char)(0x80 | ((cp >> 6) & 0x3F)); cout << (char)(0x80 | (cp & 0x3F)); }
                    else { cout << (char)(0xF0 | (cp >> 18)); cout << (char)(0x80 | ((cp >> 12) & 0x3F)); cout << (char)(0x80 | ((cp >> 6) & 0x3F)); cout << (char)(0x80 | (cp & 0x3F)); }
                    i++; continue;
                }
            }
            if (c == '"') cout << "\\\""; else if (c == '\\') cout << "\\\\";
            else if (c == '\n') cout << "\\n"; else if (c == '\r') cout << "\\r";
            else if (c == '\t') cout << "\\t";
            else if (c < 0x20 || (c >= 0xD800 && c <= 0xDFFF)) {
                cout << "\\u" << hex << setfill('0') << setw(4) << (int)c;
                cout << dec;
            } else {
                if (c < 0x80) cout << (char)c;
                else if (c < 0x800) { cout << (char)(0xC0 | (c >> 6)); cout << (char)(0x80 | (c & 0x3F)); }
                else { cout << (char)(0xE0 | (c >> 12)); cout << (char)(0x80 | ((c >> 6) & 0x3F)); cout << (char)(0x80 | (c & 0x3F)); }
            }
        }
        cout << '"';
    } else if (v.type == ValueFix::NUMBER) cout << v.raw_num;
    else if (v.type == ValueFix::BOOLEAN) cout << (v.bool_val ? "true" : "false");
    else if (v.type == ValueFix::NULLPT) cout << "null";
    else if (v.type == ValueFix::ARRAY) {
        if (v.array_val.empty()) { cout << "[]"; }
        else {
            cout << "[\n";
            for (size_t i = 0; i < v.array_val.size(); ++i) {
                cout << string(indent + 2, ' ');
                print_value(v.array_val[i], indent + 2);
                cout << (i == v.array_val.size() - 1 ? "" : ",") << "\n";
            }
            cout << string(indent, ' ') << "]";
        }
    } else if (v.type == ValueFix::OBJECT) {
        if (v.object_val.empty()) { cout << "{}"; }
        else {
            cout << "{\n";
            auto it = v.object_val.begin();
            while (it != v.object_val.end()) {
                cout << string(indent + 2, ' ');
                print_value({ValueFix::STRING, false, "", it->first, {}, {}}, indent + 2);
                cout << ": ";
                print_value(it->second, indent + 2);
                if (++it != v.object_val.end()) cout << ",";
                cout << "\n";
            }
            cout << string(indent, ' ') << "}";
        }
    }
}

// The parser needs to be integrated with ValueFix.
// Final implementation follows.
