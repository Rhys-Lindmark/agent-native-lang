#include <string>
#include <vector>
#include <map>
#include <iostream>
#include <fstream>
#include <sstream>
#include <algorithm>
#include <cstdint>
#include <cstring>

// Read entire stdin into a string
static std::string readAll() {
    std::ostringstream oss;
    oss << std::cin.rdbuf();
    return oss.str();
}

// UTF-16 code unit comparison for sorting keys
static bool utf16Less(const std::string& a, const std::string& b) {
    // Convert to UTF-16 and compare lexicographically by code units
    auto toUtf16 = [](const std::string& s) -> std::vector<uint16_t> {
        std::vector<uint16_t> result;
        size_t i = 0;
        while (i < s.size()) {
            unsigned char c = s[i];
            uint32_t cp;
            if (c < 0x80) {
                cp = c;
                i += 1;
            } else if ((c & 0xE0) == 0xC0) {
                if (i + 1 >= s.size()) break;
                cp = ((uint32_t)(c & 0x1F)) << 6;
                cp |= (s[i+1] & 0x3F);
                i += 2;
            } else if ((c & 0xF0) == 0xE0) {
                if (i + 2 >= s.size()) break;
                cp = ((uint32_t)(c & 0x0F)) << 12;
                cp |= ((uint32_t)(s[i+1] & 0x3F)) << 6;
                cp |= (s[i+2] & 0x3F);
                i += 3;
            } else if ((c & 0xF8) == 0xF0) {
                if (i + 3 >= s.size()) break;
                cp = ((uint32_t)(c & 0x07)) << 18;
                cp |= ((uint32_t)(s[i+1] & 0x3F)) << 12;
                cp |= ((uint32_t)(s[i+2] & 0x3F)) << 6;
                cp |= (s[i+3] & 0x3F);
                i += 4;
            } else {
                break;
            }
            if (cp <= 0xFFFF) {
                result.push_back((uint16_t)cp);
            } else {
                cp -= 0x10000;
                result.push_back((uint16_t)(0xD800 + (cp >> 10)));
                result.push_back((uint16_t)(0xDC00 + (cp & 0x3FF)));
            }
        }
        return result;
    };
    
    std::vector<uint16_t> ua = toUtf16(a);
    std::vector<uint16_t> ub = toUtf16(b);
    
    size_t minLen = std::min(ua.size(), ub.size());
    for (size_t i = 0; i < minLen; ++i) {
        if (ua[i] != ub[i]) return ua[i] < ub[i];
    }
    return ua.size() < ub.size();
}

// Forward declaration
struct Parser;

// JSON value types
enum class ValueType {
    Object, Array, String, Number, True, False, Null
};

struct JsonValue;

using JsonObject = std::vector<std::pair<std::string, JsonValue>>;
using JsonArray = std::vector<JsonValue>;

struct JsonValue {
    ValueType type;
    std::string strVal;      // For strings (decoded), numbers (raw text)
    JsonObject objVal;       // For objects
    JsonArray arrVal;        // For arrays
    
    JsonValue(ValueType t) : type(t) {}
    JsonValue(ValueType t, const std::string& s) : type(t), strVal(s) {}
    JsonValue(ValueType t, const JsonObject& o) : type(t), objVal(o) {}
    JsonValue(ValueType t, const JsonArray& a) : type(t), arrVal(a) {}
};

class ParseError : public std::exception {};

struct Parser {
    const std::string& input;
    size_t pos;
    
    Parser(const std::string& s) : input(s), pos(0) {}
    
    void skipWhitespace() {
        while (pos < input.size()) {
            char c = input[pos];
            if (c == ' ' || c == '\t' || c == '\r' || c == '\n') {
                pos++;
            } else {
                break;
            }
        }
    }
    
    char peek() {
        if (pos >= input.size()) throw ParseError();
        return input[pos];
    }
    
    char consume() {
        if (pos >= input.size()) throw ParseError();
        return input[pos++];
    }
    
    bool match(char c) {
        if (pos < input.size() && input[pos] == c) {
            pos++;
            return true;
        }
        return false;
    }
    
    void expect(char c) {
        if (!match(c)) throw ParseError();
    }
    
    // Decode a hex digit
    int hexDigit(char c) {
        if (c >= '0' && c <= '9') return c - '0';
        if (c >= 'a' && c <= 'f') return c - 'a' + 10;
        if (c >= 'A' && c <= 'F') return c - 'A' + 10;
        throw ParseError();
    }
    
    // Parse a unicode escape \uXXXX, returns the code point (may be surrogate pair handled in parseString)
    uint32_t parseHex4() {
        uint32_t val = 0;
        for (int i = 0; i < 4; ++i) {
            val = (val << 4) | hexDigit(consume());
        }
        return val;
    }
    
    // Encode a Unicode code point to UTF-8
    static void encodeUtf8(std::string& out, uint32_t cp) {
        if (cp <= 0x7F) {
            out += (char)cp;
        } else if (cp <= 0x7FF) {
            out += (char)(0xC0 | (cp >> 6));
            out += (char)(0x80 | (cp & 0x3F));
        } else if (cp <= 0xFFFF) {
            out += (char)(0xE0 | (cp >> 12));
            out += (char)(0x80 | ((cp >> 6) & 0x3F));
            out += (char)(0x80 | (cp & 0x3F));
        } else if (cp <= 0x10FFFF) {
            out += (char)(0xF0 | (cp >> 18));
            out += (char)(0x80 | ((cp >> 12) & 0x3F));
            out += (char)(0x80 | ((cp >> 6) & 0x3F));
            out += (char)(0x80 | (cp & 0x3F));
        }
    }
    
    // Parse a JSON string, returning decoded UTF-8 string
    std::string parseString() {
        expect('"');
        std::string result;
        
        while (true) {
            if (pos >= input.size()) throw ParseError();
            char c = input[pos];
            
            if (c == '"') {
                pos++;
                return result;
            }
            
            if (c == '\\') {
                pos++;
                if (pos >= input.size()) throw ParseError();
                char esc = input[pos++];
                
                switch (esc) {
                    case '"': result += '"'; break;
                    case '\\': result += '\\'; break;
                    case '/': result += '/'; break;
                    case 'b': result += '\b'; break;
                    case 'f': result += '\f'; break;
                    case 'n': result += '\n'; break;
                    case 'r': result += '\r'; break;
                    case 't': result += '\t'; break;
                    case 'u': {
                        uint32_t cp = parseHex4();
                        
                        // Check for surrogate pair
                        if (cp >= 0xD800 && cp <= 0xDBFF) {
                            // High surrogate, need low surrogate
                            if (pos + 1 < input.size() && input[pos] == '\\' && input[pos+1] == 'u') {
                                pos += 2;
                                uint32_t lo = parseHex4();
                                if (lo >= 0xDC00 && lo <= 0xDFFF) {
                                    cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00);
                                } else {
                                    // Invalid: unpaired high surrogate followed by non-low-surrogate
                                    // We store the high surrogate as-is? No, RFC says invalid.
                                    // Actually per task: "any unpaired surrogate becomes \u plus 4 lowercase hex digits"
                                    // But during parsing, we need to handle this. Let's keep it as the raw cp for now.
                                    // Reconstruct: we'll encode both surrogates separately later.
                                    // For now, just note that cp is a high surrogate.
                                    // Push back so we don't consume further incorrectly? 
                                    // Actually let's just treat unpaired surrogates specially.
                                    // Store high surrogate as its own codepoint representation issue.
                                    // We'll encode it directly as U+D800-U+DBFF range which will become \uDxxx on output.
                                    // So we add the high surrogate directly.
                                    encodeUtf8(result, cp);
                                    // Now process the next character which might be another escape or regular
                                    continue;
                                }
                            } else {
                                // Unpaired high surrogate
                                encodeUtf8(result, cp);
                                continue;
                            }
                        } else if (cp >= 0xDC00 && cp <= 0xDFFF) {
                            // Lone low surrogate
                            encodeUtf8(result, cp);
                            continue;
                        } else {
                            encodeUtf8(result, cp);
                        }
                        break;
                    }
                    default:
                        throw ParseError();
                }
            } else if ((unsigned char)c < 0x20) {
                // Raw control characters inside strings are invalid
                throw ParseError();
            } else {
                result += c;
                pos++;
            }
        }
    }
    
    // Parse a number, returning the exact text
    std::string parseNumber() {
        size_t start = pos;
        
        // Optional minus
        if (peek() == '-') {
            consume();
        }
        
        // Integer part
        if (pos >= input.size()) throw ParseError();
        char c = peek();
        
        if (c == '0') {
            consume();
            // After leading zero, must not have a digit
            if (pos < input.size() && input[pos] >= '0' && input[pos] <= '9') {
                throw ParseError();
            }
        } else if (c >= '1' && c <= '9') {
            while (pos < input.size() && input[pos] >= '0' && input[pos] <= '9') {
                pos++;
            }
        } else {
            throw ParseError();
        }
        
        // Fractional part
        if (pos < input.size() && peek() == '.') {
            consume();
            if (pos >= input.size() || input[pos] < '0' || input[pos] > '9') {
                throw ParseError();
            }
            while (pos < input.size() && input[pos] >= '0' && input[pos] <= '9') {
                pos++;
            }
        }
        
        // Exponent part
        if (pos < input.size() && (peek() == 'e' || peek() == 'E')) {
            consume();
            if (pos < input.size() && (peek() == '+' || peek() == '-')) {
                consume();
            }
            if (pos >= input.size() || input[pos] < '0' || input[pos] > '9') {
                throw ParseError();
            }
            while (pos < input.size() && input[pos] >= '0' && input[pos] <= '9') {
                pos++;
            }
        }
        
        return input.substr(start, pos - start);
    }
    
    // Parse a value
    JsonValue parseValue() {
        skipWhitespace();
        if (pos >= input.size()) throw ParseError();
        
        char c = peek();
        
        if (c == '{') {
            return parseObject();
        } else if (c == '[') {
            return parseArray();
        } else if (c == '"') {
            std::string s = parseString();
            return JsonValue(ValueType::String, s);
        } else if (c == 't') {
            if (input.compare(pos, 4, "true") == 0) {
                pos += 4;
                return JsonValue(ValueType::True);
            }
            throw ParseError();
        } else if (c == 'f') {
            if (input.compare(pos, 5, "false") == 0) {
                pos += 5;
                return JsonValue(ValueType::False);
            }
            throw ParseError();
        } else if (c == 'n') {
            if (input.compare(pos, 4, "null") == 0) {
                pos += 4;
                return JsonValue(ValueType::Null);
            }
            throw ParseError();
        } else if (c == '-' || (c >= '0' && c <= '9')) {
            std::string num = parseNumber();
            return JsonValue(ValueType::Number, num);
        } else {
            throw ParseError();
        }
    }
    
    // Parse an object
    JsonValue parseObject() {
        expect('{');
        skipWhitespace();
        
        JsonObject members;
        
        if (peek() == '}') {
            pos++;
            return JsonValue(ValueType::Object, members);
        }
        
        while (true) {
            skipWhitespace();
            if (peek() != '"') throw ParseError();
            std::string key = parseString();
            skipWhitespace();
            expect(':');
            skipWhitespace();
            JsonValue val = parseValue();
            
            // Last value wins for duplicate keys
            bool found = false;
            for (auto& m : members) {
                if (m.first == key) {
                    m.second = val;
                    found = true;
                    break;
                }
            }
            if (!found) {
                members.emplace_back(key, val);
            }
            
            skipWhitespace();
            if (match(',')) {
                skipWhitespace();
                if (peek() == '}') {
                    throw ParseError(); // Trailing comma
                }
                continue;
            } else if (match('}')) {
                break;
            } else {
                throw ParseError();
            }
        }
        
        return JsonValue(ValueType::Object, members);
    }
    
    // Parse an array
    JsonValue parseArray() {
        expect('[');
        skipWhitespace();
        
        JsonArray elements;
        
        if (peek() == ']') {
            pos++;
            return JsonValue(ValueType::Array, elements);
        }
        
        while (true) {
            skipWhitespace();
            JsonValue val = parseValue();
            elements.push_back(val);
            
            skipWhitespace();
            if (match(',')) {
                skipWhitespace();
                if (peek() == ']') {
                    throw ParseError(); // Trailing comma
                }
                continue;
            } else if (match(']')) {
                break;
            } else {
                throw ParseError();
            }
        }
        
        return JsonValue(ValueType::Array, elements);
    }
    
    // Parse the complete document
    JsonValue parseDocument() {
        skipWhitespace();
        JsonValue v = parseValue();
        skipWhitespace();
        if (pos != input.size()) {
            throw ParseError(); // Trailing garbage
        }
        return v;
    }
};

// Output functions
static void writeIndent(int level) {
    for (int i = 0; i < level; ++i) {
        std::cout << "  ";
    }
}

static void writeString(const std::string& s) {
    std::cout << '"';
    for (unsigned char c : s) {
        if (c == '"') {
            std::cout << "\\\"";
        } else if (c == '\\') {
            std::cout << "\\\\";
        } else if (c == '\n') {
            std::cout << "\\n";
        } else if (c == '\t') {
            std::cout << "\\t";
        } else if (c == '\r') {
            std::cout << "\\r";
        } else if (c < 0x20) {
            // Other control characters below U+0020
            char buf[8];
            snprintf(buf, sizeof(buf), "\\u%04x", (unsigned int)c);
            std::cout << buf;
        } else {
            // Printable ASCII and non-ASCII (UTF-8 bytes) printed as-is
            std::cout << c;
        }
    }
    std::cout << '"';
}

static void writeValue(const JsonValue& v, int indentLevel);

static void writeObject(const JsonObject& obj, int indentLevel) {
    if (obj.empty()) {
        std::cout << "{}";
        return;
    }
    
    std::cout << "{\n";
    
    // Sort members by UTF-16 code units of keys
    JsonObject sorted = obj;
    std::sort(sorted.begin(), sorted.end(), [](const auto& a, const auto& b) {
        return utf16Less(a.first, b.first);
    });
    
    for (size_t i = 0; i < sorted.size(); ++i) {
        writeIndent(indentLevel + 1);
        writeString(sorted[i].first);
        std::cout << ": ";
        writeValue(sorted[i].second, indentLevel + 1);
        if (i + 1 < sorted.size()) {
            std::cout << ",";
        }
        std::cout << "\n";
    }
    
    writeIndent(indentLevel);
    std::cout << "}";
}

static void writeArray(const JsonArray& arr, int indentLevel) {
    if (arr.empty()) {
        std::cout << "[]";
        return;
    }
    
    std::cout << "[\n";
    
    for (size_t i = 0; i < arr.size(); ++i) {
        writeIndent(indentLevel + 1);
        writeValue(arr[i], indentLevel + 1);
        if (i + 1 < arr.size()) {
            std::cout << ",";
        }
        std::cout << "\n";
    }
    
    writeIndent(indentLevel);
    std::cout << "]";
}

static void writeValue(const JsonValue& v, int indentLevel) {
    switch (v.type) {
        case ValueType::Object:
            writeObject(v.objVal, indentLevel);
            break;
        case ValueType::Array:
            writeArray(v.arrVal, indentLevel);
            break;
        case ValueType::String:
            writeString(v.strVal);
            break;
        case ValueType::Number:
            std::cout << v.strVal;
            break;
        case ValueType::True:
            std::cout << "true";
            break;
        case ValueType::False:
            std::cout << "false";
            break;
        case ValueType::Null:
            std::cout << "null";
            break;
    }
}

int main() {
    std::string input = readAll();
    
    try {
        Parser parser(input);
        JsonValue root = parser.parseDocument();
        writeValue(root, 0);
        std::cout << "\n";
    } catch (ParseError&) {
        std::cout << "ERR\n";
    }
    
    return 0;
}
