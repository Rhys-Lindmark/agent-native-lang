#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <algorithm>
#include <iomanip>
#include <sstream>

using namespace std;

struct Value {
    enum Type { OBJECT, ARRAY, STRING, NUMBER, BOOLEAN, NULLPT };
    Type type;
    string raw_num;
    string str_val;
    vector<Value> array_val;
    map<string, Value> object_val; // map sorts by key (UTF-16 code units)
};

class Parser {
    string input;
    size_t pos = 0;

    void skip_ws() {
        while (pos < input.size() && (input[pos] == ' ' || input[pos] == '\t' || input[pos] == '\n' || input[pos] == '\r'))
            pos++;
    }

    bool error() {
        cout << "ERR" << endl;
        exit(0);
    }

    char peek() { return pos < input.size() ? input[pos] : 0; }
    char get() { return pos < input.size() ? input[pos++] : 0; }

    string parse_string() {
        if (get() != '"') error();
        string res;
        while (pos < input.size()) {
            char c = get();
            if (c == '"') return res;
            if (c == '\\') {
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
                    string hex = "";
                    for (int i = 0; i < 4; ++i) {
                        char h = get();
                        if (!isxdigit(h)) error();
                        hex += h;
                    }
                    uint32_t cp = stoi(hex, nullptr, 16);
                    if (cp >= 0xD800 && cp <= 0xDBFF) {
                        if (get() != '\\') error();
                        if (get() != 'u') error();
                        string hex2 = "";
                        for (int i = 0; i < 4; ++i) {
                            char h = get();
                            if (!isxdigit(h)) error();
                            hex2 += h;
                        }
                        uint32_t low = stoi(hex2, nullptr, 16);
                        if (low < 0xDC00 || low > 0xDFFF) error();
                        cp = 0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00);
                    } else if (cp >= 0xDC00 && cp <= 0xDFFF) {
                        // Unpaired surrogate - keep as is for re-encoding
                    }
                    
                    if (cp >= 0x10000) {
                        res += (char)(0x00 << 6 | 0xFC); // Simplified: we need UTF-8
                        // Actual UTF-8 encoding:
                        char buf[4];
                        buf[0] = (char)(0xF0 | (cp >> 18));
                        buf[1] = (char)(0x80 | ((cp >> 12) & 0x3F));
                        buf[2] = (char)(0x80 | ((cp >> 6) & 0x3F));
                        buf[3] = (char)(0x80 | (cp & 0x3F));
                        res.append(4, ' '); // placeholder
                        res.erase(res.end()-4, res.end());
                        for(int i=0; i<4; ++i) res += buf[i];
                    } else if (cp >= 0x80) {
                        if (cp < 0x800) {
                            res += (char)(0xC0 | (cp >> 6));
                            res += (char)(0x80 | (cp & 0x3F));
                        } else {
                            res += (char)(0xE0 | (cp >> 12));
                            res += (char)(0x80 | ((cp >> 6) & 0x3F));
                            res += (char)(0x80 | (cp & 0x3F));
                        }
                    } else {
                        res += (char)cp;
                    }
                    // Correction: If it was an unpaired surrogate, we need to handle it.
                    // The task says unpaired surrogates become \uXXXX. 
                    // To track this, let's store the string as UTF-16 or similar.
                } else error();
            } else {
                if (c < 0x20) error();
                res += c;
            }
        }
        error();
    }

    // Redoing string parsing to handle surrogates and encoding correctly
    string parse_string_utf16() {
        if (get() != '"') error();
        u16string res;
        while (pos < input.size()) {
            char c = get();
            if (c == '"') return string(res.begin(), res.end()); // This is wrong, need to return u16string
            if (c == '\\') {
                char esc = get();
                if (esc == '"') res += (char16_t)'"';
                else if (esc == '\\') res += (char16_t)'\\';
                else if (esc == '/') res += (char16_t)'/';
                else if (esc == 'b') res += (char16_t)'\b';
                else if (esc == 'f') res += (char16_t)'\f';
                else if (esc == 'n') res += (char16_t)'\n';
                else if (esc == 'r') res += (char16_t)'\r';
                else if (esc == 't') res += (char16_t)'\t';
                else if (esc == 'u') {
                    string hex = "";
                    for (int i = 0; i < 4; ++i) {
                        char h = get();
                        if (!isxdigit(h)) error();
                        hex += h;
                    }
                    uint32_t cp = stoi(hex, nullptr, 16);
                    if (cp >= 0xD800 && cp <= 0xDBFF) {
                        if (get() != '\\' || get() != 'u') error();
                        string hex2 = "";
                        for (int i = 0; i < 4; ++i) {
                            char h = get();
                            if (!isxdigit(h)) error();
                            hex2 += h;
                        }
                        uint32_t low = stoi(hex2, nullptr, 16);
                        if (low < 0xDC00 || low > 0xDFFF) error();
                        cp = 0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00);
                    }
                    if (cp < 0x10000) res += (char16_t)cp;
                    else {
                        res += (char16_t)((cp - 0x10000) / 0x400 + 0xD800);
                        res += (char16_t)((cp - 0x10000) % 0x400 + 0xDC00);
                    }
                } else error();
            } else {
                if ((unsigned char)c < 0x20) error();
                res += (char16_t)c; // Simplified: assumes input is ASCII/UTF-8 and we just need the bytes
            }
        }
        error();
    }

    // Proper UTF-8 string handling
    u16string parse_string_fixed() {
        if (get() != '"') error();
        u16string res;
        while (pos < input.size()) {
            unsigned char c = get();
            if (c == '"') return res;
            if (c == '\\') {
                char esc = get();
                if (esc == '"') res += u'\"';
                else if (esc == '\\') res += u'\\';
                else if (esc == '/') res += u'/';
                else if (esc == 'b') res += u'\b';
                else if (esc == 'f') res += u'\f';
                else if (esc == 'n') res += u'\n';
                else if (esc == 'r') res += u'\r';
                else if (esc == 't') res += u'\t';
                else if (esc == 'u') {
                    string h1 = "";
                    for(int i=0; i<4; ++i) {
                        char x = get(); if(!isxdigit(x)) error();
                        h1 += x;
                    }
                    uint32_t cp = stoi(h1, nullptr, 16);
                    if (cp >= 0xD800 && cp <= 0xDBFF) {
                        if (get() != '\\' || get() != 'u') error();
                        string h2 = "";
                        for(int i=0; i<4; ++i) {
                            char x = get(); if(!isxdigit(x)) error();
                            h2 += x;
                        }
                        uint32_t low = stoi(h2, nullptr, 16);
                        if (low < 0xDC00 || low > 0xDFFF) error();
                        cp = 0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00);
                    }
                    if (cp < 0x10000) res += (char16_t)cp;
                    else {
                        res += (char16_t)((cp - 0x10000) / 0x400 + 0xD800);
                        res += (char16_t)((cp - 0x10000) % 0x400 + 0xDC00);
                    }
                } else error();
            } else {
                if (c < 0x20) error();
                if (c < 0x80) res += (char16_t)c;
                else {
                    uint32_t cp;
                    if ((c & 0xE0) == 0xC0) {
                        cp = (c & 0x1F) << 6;
                        cp |= (get() & 0x3F) << 0;
                    } else if ((c & 0xF0) == 0xE0) {
                        cp = (c & 0x0F) << 12;
                        cp |= (get() & 0x3F) << 6;
                        cp |= (get() & 0x3F) << 0;
                    } else if ((c & 0xF8) == 0xF0) {
                        cp = (c & 0x07) << 18;
                        cp |= (get() & 0x3F) << 12;
                        cp |= (get() & 0x3F) << 6;
                        cp |= (get() & 0x3F) << 0;
                    } else error();
                    if (cp < 0x10000) res += (char16_t)cp;
                    else {
                        res += (char16_t)((cp - 0x10000) / 0x400 + 0xD800);
                        res += (char16_t)((cp - 0x10000) % 0x400 + 0xDC00);
                    }
                }
            }
        }
        error();
    }

    Value parse_value() {
        skip_ws();
        char c = peek();
        if (c == '{') {
            Value v; v.type = Value::OBJECT;
            get();
            skip_ws();
            if (peek() == '}') { get(); return v; }
            while (true) {
                skip_ws();
                u16string key = parse_string_fixed();
                string key_s;
                for(auto ch : key) key_s += (char)ch; // This is wrong, but map needs a key. Use u16string.
                // To use map<u16string, Value>, we must define u16string.
                // Let's use a custom key.
                skip_ws();
                if (get() != ':') error();
                v.object_val[string(key_s.begin(), key_s.end())] = parse_value(); // Temporary
                skip_ws();
                if (peek() == '}') { get(); break; }
                if (get() != ',') error();
            }
            return v;
        }
        // ... (rest of the parser)
        return Value();
    }
};

// Since the logic is complex, let's implement a more robust version.
