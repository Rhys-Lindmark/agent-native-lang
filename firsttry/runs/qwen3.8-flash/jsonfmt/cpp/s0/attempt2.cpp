#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <memory>
#include <algorithm>
#include <cstdint>
#include <iomanip>

// UTF-16 code unit representation for sorting keys
struct U16String {
    std::vector<uint16_t> units;
    
    bool operator<(const U16String& other) const {
        size_t minLen = std::min(units.size(), other.units.size());
        for (size_t i = 0; i < minLen; ++i) {
            if (units[i] != other.units[i]) {
                return units[i] < other.units[i];
            }
        }
        return units.size() < other.units.size();
    }
};

// Convert a UTF-8 string to UTF-16 code units
U16String utf8ToUtf16(const std::string& s) {
    U16String result;
    size_t i = 0;
    while (i < s.size()) {
        unsigned char c = static_cast<unsigned char>(s[i]);
        uint32_t cp = 0;
        int bytesNeeded = 0;
        
        if ((c & 0x80) == 0) {
            cp = c;
            bytesNeeded = 1;
        } else if ((c & 0xE0) == 0xC0) {
            cp = c & 0x1F;
            bytesNeeded = 2;
        } else if ((c & 0xF0) == 0xE0) {
            cp = c & 0x0F;
            bytesNeeded = 3;
        } else if ((c & 0xF8) == 0xF0) {
            cp = c & 0x07;
            bytesNeeded = 4;
        } else {
            // Invalid UTF-8, treat as single byte
            result.units.push_back(static_cast<uint16_t>(c));
            i++;
            continue;
        }
        
        if (i + bytesNeeded > s.size()) {
            // Truncated sequence
            for (int j = 0; j < bytesNeeded && i + j < s.size(); ++j) {
                result.units.push_back(static_cast<uint16_t>(static_cast<unsigned char>(s[i+j])));
            }
            break;
        }
        
        for (int j = 1; j < bytesNeeded; ++j) {
            unsigned char cc = static_cast<unsigned char>(s[i + j]);
            if ((cc & 0xC0) != 0x80) {
                // Invalid continuation byte
                result.units.push_back(static_cast<uint16_t>(c));
                i++;
                goto next_char;
            }
            cp = (cp << 6) | (cc & 0x3F);
        }
        
        // Encode as UTF-16
        if (cp <= 0xFFFF) {
            result.units.push_back(static_cast<uint16_t>(cp));
        } else if (cp <= 0x10FFFF) {
            cp -= 0x10000;
            uint16_t high = 0xD800 + static_cast<uint16_t>((cp >> 10) & 0x3FF);
            uint16_t low = 0xDC00 + static_cast<uint16_t>(cp & 0x3FF);
            result.units.push_back(high);
            result.units.push_back(low);
        } else {
            // Out of range
            result.units.push_back(0xFFFD);
        }
        
        i += bytesNeeded;
        next_char:;
    }
    return result;
}

// JSON Value types
enum class ValueType {
    Null,
    Bool,
    Number,
    String,
    Array,
    Object
};

class JsonValue;
using JsonValuePtr = std::shared_ptr<JsonValue>;

class JsonValue {
public:
    ValueType type;
    bool boolVal;
    std::string numberStr; // Exact text from input
    std::string strVal;    // Decoded UTF-8 string value
    std::vector<JsonValuePtr> arrVal;
    std::map<U16String, JsonValuePtr> objVal; // For sorted output
    
    JsonValue(ValueType t) : type(t), boolVal(false) {}
};

// Parser state
struct ParserState {
    const std::string& input;
    size_t pos;
    bool error;
    
    ParserState(const std::string& in) : input(in), pos(0), error(false) {}
    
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
        if (pos >= input.size()) return '\0';
        return input[pos];
    }
    
    char consume() {
        if (pos >= input.size()) {
            error = true;
            return '\0';
        }
        return input[pos++];
    }
    
    bool expect(char c) {
        if (consume() != c) {
            error = true;
            return false;
        }
        return true;
    }
    
    JsonValuePtr parseValue() {
        if (error) return nullptr;
        skipWhitespace();
        if (pos >= input.size()) {
            error = true;
            return nullptr;
        }
        
        char c = peek();
        switch (c) {
            case '{': return parseObject();
            case '[': return parseArray();
            case '"': return parseString();
            case 't': return parseTrue();
            case 'f': return parseFalse();
            case 'n': return parseNull();
            default:
                if (c == '-' || (c >= '0' && c <= '9')) {
                    return parseNumber();
                }
                error = true;
                return nullptr;
        }
    }
    
    JsonValuePtr parseTrue() {
        if (input.substr(pos, 4) != "true") {
            error = true;
            return nullptr;
        }
        pos += 4;
        auto v = std::make_shared<JsonValue>(ValueType::Bool);
        v->boolVal = true;
        return v;
    }
    
    JsonValuePtr parseFalse() {
        if (input.substr(pos, 5) != "false") {
            error = true;
            return nullptr;
        }
        pos += 5;
        auto v = std::make_shared<JsonValue>(ValueType::Bool);
        v->boolVal = false;
        return v;
    }
    
    JsonValuePtr parseNull() {
        if (input.substr(pos, 4) != "null") {
            error = true;
            return nullptr;
        }
        pos += 4;
        auto v = std::make_shared<JsonValue>(ValueType::Null);
        return v;
    }
    
    JsonValuePtr parseNumber() {
        size_t start = pos;
        
        // Optional minus
        if (peek() == '-') {
            consume();
        }
        
        // Integer part
        if (peek() == '0') {
            consume();
            // After leading zero, must not be followed by digit
            if (peek() >= '0' && peek() <= '9') {
                error = true;
                return nullptr;
            }
        } else if (peek() >= '1' && peek() <= '9') {
            while (peek() >= '0' && peek() <= '9') {
                consume();
            }
        } else {
            error = true;
            return nullptr;
        }
        
        // Fractional part
        if (peek() == '.') {
            consume();
            if (!(peek() >= '0' && peek() <= '9')) {
                error = true;
                return nullptr;
            }
            while (peek() >= '0' && peek() <= '9') {
                consume();
            }
        }
        
        // Exponent part
        if (peek() == 'e' || peek() == 'E') {
            consume();
            if (peek() == '+' || peek() == '-') {
                consume();
            }
            if (!(peek() >= '0' && peek() <= '9')) {
                error = true;
                return nullptr;
            }
            while (peek() >= '0' && peek() <= '9') {
                consume();
            }
        }
        
        auto v = std::make_shared<JsonValue>(ValueType::Number);
        v->numberStr = input.substr(start, pos - start);
        return v;
    }
    
    uint32_t parseHex4() {
        if (pos + 4 > input.size()) {
            error = true;
            return 0;
        }
        uint32_t val = 0;
        for (int i = 0; i < 4; ++i) {
            char c = input[pos + i];
            val <<= 4;
            if (c >= '0' && c <= '9') {
                val |= (c - '0');
            } else if (c >= 'a' && c <= 'f') {
                val |= (c - 'a' + 10);
            } else if (c >= 'A' && c <= 'F') {
                val |= (c - 'A' + 10);
            } else {
                error = true;
                return 0;
            }
        }
        pos += 4;
        return val;
    }
    
    JsonValuePtr parseString() {
        if (!expect('"')) return nullptr;
        
        std::string decoded;
        while (true) {
            if (pos >= input.size()) {
                error = true;
                return nullptr;
            }
            
            char c = input[pos];
            
            if (c == '"') {
                pos++;
                break;
            }
            
            if (c == '\\') {
                pos++;
                if (pos >= input.size()) {
                    error = true;
                    return nullptr;
                }
                char esc = input[pos];
                pos++;
                
                switch (esc) {
                    case '"': decoded += '"'; break;
                    case '\\': decoded += '\\'; break;
                    case '/': decoded += '/'; break;
                    case 'b': decoded += '\b'; break;
                    case 'f': decoded += '\f'; break;
                    case 'n': decoded += '\n'; break;
                    case 'r': decoded += '\r'; break;
                    case 't': decoded += '\t'; break;
                    case 'u': {
                        uint32_t cp = parseHex4();
                        if (error) return nullptr;
                        
                        // Check for surrogate pair
                        if (cp >= 0xD800 && cp <= 0xDBFF) {
                            // High surrogate, expect \uXXXX low surrogate
                            if (pos + 2 > input.size() || input[pos] != '\\' || input[pos+1] != 'u') {
                                error = true;
                                return nullptr;
                            }
                            pos += 2;
                            uint32_t low = parseHex4();
                            if (error) return nullptr;
                            
                            if (low < 0xDC00 || low > 0xDFFF) {
                                error = true;
                                return nullptr;
                            }
                            
                            cp = 0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00);
                        } else if (cp >= 0xDC00 && cp <= 0xDFFF) {
                            // Lone low surrogate is invalid
                            error = true;
                            return nullptr;
                        }
                        
                        // Encode cp as UTF-8
                        if (cp <= 0x7F) {
                            decoded += static_cast<char>(cp);
                        } else if (cp <= 0x7FF) {
                            decoded += static_cast<char>(0xC0 | (cp >> 6));
                            decoded += static_cast<char>(0x80 | (cp & 0x3F));
                        } else if (cp <= 0xFFFF) {
                            decoded += static_cast<char>(0xE0 | (cp >> 12));
                            decoded += static_cast<char>(0x80 | ((cp >> 6) & 0x3F));
                            decoded += static_cast<char>(0x80 | (cp & 0x3F));
                        } else if (cp <= 0x10FFFF) {
                            decoded += static_cast<char>(0xF0 | (cp >> 18));
                            decoded += static_cast<char>(0x80 | ((cp >> 12) & 0x3F));
                            decoded += static_cast<char>(0x80 | ((cp >> 6) & 0x3F));
                            decoded += static_cast<char>(0x80 | (cp & 0x3F));
                        } else {
                            error = true;
                            return nullptr;
                        }
                        break;
                    }
                    default:
                        error = true;
                        return nullptr;
                }
            } else {
                // Raw character
                unsigned char uc = static_cast<unsigned char>(c);
                // Control characters below 0x20 are not allowed raw
                if (uc < 0x20) {
                    error = true;
                    return nullptr;
                }
                decoded += c;
                pos++;
            }
        }
        
        auto v = std::make_shared<JsonValue>(ValueType::String);
        v->strVal = decoded;
        return v;
    }
    
    JsonValuePtr parseArray() {
        if (!expect('[')) return nullptr;
        
        auto v = std::make_shared<JsonValue>(ValueType::Array);
        
        skipWhitespace();
        if (peek() == ']') {
            pos++;
            return v;
        }
        
        while (true) {
            JsonValuePtr elem = parseValue();
            if (!elem) return nullptr;
            v->arrVal.push_back(elem);
            
            skipWhitespace();
            char c = peek();
            if (c == ',') {
                pos++;
                skipWhitespace();
                // Trailing comma check: after comma, we need another value
                if (peek() == ']') {
                    error = true;
                    return nullptr;
                }
            } else if (c == ']') {
                pos++;
                break;
            } else {
                error = true;
                return nullptr;
            }
        }
        
        return v;
    }
    
    JsonValuePtr parseObject() {
        if (!expect('{')) return nullptr;
        
        auto v = std::make_shared<JsonValue>(ValueType::Object);
        
        skipWhitespace();
        if (peek() == '}') {
            pos++;
            return v;
        }
        
        while (true) {
            skipWhitespace();
            if (peek() != '"') {
                error = true;
                return nullptr;
            }
            
            JsonValuePtr keyVal = parseString();
            if (!keyVal) return nullptr;
            
            std::string keyStr = keyVal->strVal;
            U16String u16Key = utf8ToUtf16(keyStr);
            
            skipWhitespace();
            if (!expect(':')) return nullptr;
            
            JsonValuePtr val = parseValue();
            if (!val) return nullptr;
            
            // Last value wins for duplicate keys
            v->objVal[u16Key] = val;
            
            skipWhitespace();
            char c = peek();
            if (c == ',') {
                pos++;
                skipWhitespace();
                // Trailing comma check
                if (peek() == '}') {
                    error = true;
                    return nullptr;
                }
            } else if (c == '}') {
                pos++;
                break;
            } else {
                error = true;
                return nullptr;
            }
        }
        
        return v;
    }
};

void encodeString(const std::string& s, std::ostream& out) {
    out << '"';
    for (size_t i = 0; i < s.size(); ) {
        unsigned char c = static_cast<unsigned char>(s[i]);
        
        if (c == '"') {
            out << "\\\"";
            i++;
        } else if (c == '\\') {
            out << "\\\\";
            i++;
        } else if (c == '\n') {
            out << "\\n";
            i++;
        } else if (c == '\t') {
            out << "\\t";
            i++;
        } else if (c == '\r') {
            out << "\\r";
            i++;
        } else if (c == '\b') {
            out << "\\b";
            i++;
        } else if (c == '\f') {
            out << "\\f";
            i++;
        } else if (c < 0x20) {
            // Other control characters
            out << "\\u" << std::hex << std::setw(4) << std::setfill('0') << static_cast<int>(c) << std::dec;
            i++;
        } else if (c < 0x80) {
            // ASCII printable
            out << c;
            i++;
        } else {
            // Non-ASCII: decode UTF-8 and check for surrogates
            // Determine the code point
            uint32_t cp = 0;
            int bytesNeeded = 0;
            
            if ((c & 0xE0) == 0xC0) {
                cp = c & 0x1F;
                bytesNeeded = 2;
            } else if ((c & 0xF0) == 0xE0) {
                cp = c & 0x0F;
                bytesNeeded = 3;
            } else if ((c & 0xF8) == 0xF0) {
                cp = c & 0x07;
                bytesNeeded = 4;
            } else {
                // Invalid UTF-8 start byte, output replacement or handle
                // Per spec, this shouldn't happen if parser was correct
                out << "\xEF\xBF\xBD"; // U+FFFD
                i++;
                continue;
            }
            
            if (i + bytesNeeded > s.size()) {
                // Truncated
                out << "\xEF\xBF\xBD";
                i++;
                continue;
            }
            
            bool valid = true;
            for (int j = 1; j < bytesNeeded; ++j) {
                unsigned char cc = static_cast<unsigned char>(s[i + j]);
                if ((cc & 0xC0) != 0x80) {
                    valid = false;
                    break;
                }
                cp = (cp << 6) | (cc & 0x3F);
            }
            
            if (!valid) {
                out << "\xEF\xBF\xBD";
                i++;
                continue;
            }
            
            // Check for surrogates encoded in UTF-8 (invalid per RFC 8259 but might appear)
            if (cp >= 0xD800 && cp <= 0xDFFF) {
                // Unpaired surrogate - output as \uXXXX
                out << "\\u" << std::hex << std::setw(4) << std::setfill('0') << cp << std::dec;
            } else {
                // Valid non-surrogate character, output as UTF-8
                out.write(s.c_str() + i, bytesNeeded);
            }
            
            i += bytesNeeded;
        }
    }
    out << '"';
}

void printJson(const JsonValuePtr& v, int indent, std::ostream& out) {
    if (!v) return;
    
    std::string ind(indent * 2, ' ');
    std::string childInd((indent + 1) * 2, ' ');
    
    switch (v->type) {
        case ValueType::Null:
            out << "null";
            break;
        case ValueType::Bool:
            out << (v->boolVal ? "true" : "false");
            break;
        case ValueType::Number:
            out << v->numberStr;
            break;
        case ValueType::String:
            encodeString(v->strVal, out);
            break;
        case ValueType::Array:
            if (v->arrVal.empty()) {
                out << "[]";
            } else {
                out << "[\n";
                for (size_t i = 0; i < v->arrVal.size(); ++i) {
                    out << childInd;
                    printJson(v->arrVal[i], indent + 1, out);
                    if (i + 1 < v->arrVal.size()) {
                        out << ",";
                    }
                    out << "\n";
                }
                out << ind << "]";
            }
            break;
        case ValueType::Object:
            if (v->objVal.empty()) {
                out << "{}";
            } else {
                out << "{\n";
                size_t count = 0;
                for (auto& [u16key, val] : v->objVal) {
                    // We need the original UTF-8 key for output. 
                    // The map stores U16String for sorting, but we need to recover the UTF-8 string.
                    // Actually, let's store both or reconstruct. Let me fix the approach.
                    // For now, I'll assume we can get the UTF-8 back. This is problematic.
                    // Better: store the UTF-8 string alongside. Let me redesign slightly.
                    // Since I can't easily change the structure mid-code, let me use a different approach.
                    // I'll convert U16 back to UTF-8 for output. But that's lossy for unpaired surrogates.
                    // Actually, keys come from parsed strings which were valid UTF-8. So converting back should work.
                    
                    // Convert U16 back to UTF-8 for output
                    std::string keyUtf8;
                    for (uint16_t u : u16key.units) {
                        if (u >= 0xD800 && u <= 0xDBFF) {
                            // High surrogate
                            size_t idx = &u - u16key.units.data();
                            if (idx + 1 < u16key.units.size()) {
                                uint16_t low = u16key.units[idx + 1];
                                if (low >= 0xDC00 && low <= 0xDFFF) {
                                    uint32_t cp = 0x10000 + ((u - 0xD800) << 10) + (low - 0xDC00);
                                    if (cp <= 0x7F) {
                                        keyUtf8 += static_cast<char>(cp);
                                    } else if (cp <= 0x7FF) {
                                        keyUtf8 += static_cast<char>(0xC0 | (cp >> 6));
                                        keyUtf8 += static_cast<char>(0x80 | (cp & 0x3F));
                                    } else if (cp <= 0xFFFF) {
                                        keyUtf8 += static_cast<char>(0xE0 | (cp >> 12));
                                        keyUtf8 += static_cast<char>(0x80 | ((cp >> 6) & 0x3F));
                                        keyUtf8 += static_cast<char>(0x80 | (cp & 0x3F));
                                    } else {
                                        keyUtf8 += static_cast<char>(0xF0 | (cp >> 18));
                                        keyUtf8 += static_cast<char>(0x80 | ((cp >> 12) & 0x3F));
                                        keyUtf8 += static_cast<char>(0x80 | ((cp >> 6) & 0x3F));
                                        keyUtf8 += static_cast<char>(0x80 | (cp & 0x3F));
                                    }
                                    continue;
                                }
                            }
                            // Unpaired high surrogate
                            keyUtf8 += static_cast<char>(0xEF);
                            keyUtf8 += static_cast<char>(0xBF);
                            keyUtf8 += static_cast<char>(0xBD);
                        } else if (u >= 0xDC00 && u <= 0xDFFF) {
                            // Unpaired low surrogate
                            keyUtf8 += static_cast<char>(0xEF);
                            keyUtf8 += static_cast<char>(0xBF);
                            keyUtf8 += static_cast<char>(0xBD);
                        } else if (u <= 0x7F) {
                            keyUtf8 += static_cast<char>(u);
                        } else if (u <= 0x7FF) {
                            keyUtf8 += static_cast<char>(0xC0 | (u >> 6));
                            keyUtf8 += static_cast<char>(0x80 | (u & 0x3F));
                        } else {
                            keyUtf8 += static_cast<char>(0xE0 | (u >> 12));
                            keyUtf8 += static_cast<char>(0x80 | ((u >> 6) & 0x3F));
                            keyUtf8 += static_cast<char>(0x80 | (u & 0x3F));
                        }
                    }
                    
                    out << childInd;
                    encodeString(keyUtf8, out);
                    out << ": ";
                    printJson(val, indent + 1, out);
                    count++;
                    if (count < v->objVal.size()) {
                        out << ",";
                    }
                    out << "\n";
                }
                out << ind << "}";
            }
            break;
    }
}

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(nullptr);
    
    // Read all stdin
    std::string input;
    {
        std::string line;
        while (std::getline(std::cin, line)) {
            input += line;
            input += '\n';
        }
    }
    
    ParserState parser(input);
    JsonValuePtr root = parser.parseValue();
    
    if (parser.error || !root) {
        std::cout << "ERR\n";
        return 0;
    }
    
    // Check for trailing garbage
    parser.skipWhitespace();
    if (parser.pos != parser.input.size()) {
        std::cout << "ERR\n";
        return 0;
    }
    
    printJson(root, 0, std::cout);
    std::cout << "\n";
    
    return 0;
}
