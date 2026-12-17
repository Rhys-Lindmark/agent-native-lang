#include <algorithm>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <string_view>
#include <vector>

namespace {

struct Value;
using ValuePtr = std::unique_ptr<Value>;

struct Value {
    enum class Kind { Null, Bool, Number, String, Array, Object } kind = Kind::Null;
    bool boolValue = false;
    std::string numberText;
    std::string stringValue; // decoded UTF-8
    std::vector<ValuePtr> array;
    std::vector<std::pair<std::string, ValuePtr>> object;
};

struct ParseFailure {};

class Parser {
public:
    explicit Parser(std::string_view input) : input_(input) {}

    Value parse() {
        skipWs();
        Value v = parseValue();
        skipWs();
        if (pos_ != input_.size()) throw ParseFailure{};
        return v;
    }

private:
    std::string_view input_;
    size_t pos_ = 0;

    bool eof() const { return pos_ >= input_.size(); }
    char peek() const {
        if (eof()) throw ParseFailure{};
        return input_[pos_];
    }
    char get() {
        if (eof()) throw ParseFailure{};
        return input_[pos_++];
    }
    void skipWs() {
        while (!eof()) {
            char c = input_[pos_];
            if (c == ' ' || c == '\t' || c == '\r' || c == '\n') ++pos_;
            else break;
        }
    }

    Value parseValue() {
        if (eof()) throw ParseFailure{};
        char c = peek();
        switch (c) {
            case 'n': return parseLiteral("null", Value::Kind::Null, false);
            case 't': return parseLiteral("true", Value::Kind::Bool, true);
            case 'f': return parseLiteral("false", Value::Kind::Bool, false);
            case '"': {
                Value v;
                v.kind = Value::Kind::String;
                v.stringValue = parseString();
                return v;
            }
            case '[': return parseArray();
            case '{': return parseObject();
            default:
                if (c == '-' || (c >= '0' && c <= '9')) return parseNumber();
                throw ParseFailure{};
        }
    }

    Value parseLiteral(std::string_view lit, Value::Kind k, bool b) {
        if (input_.substr(pos_, lit.size()) != lit) throw ParseFailure{};
        pos_ += lit.size();
        Value v;
        v.kind = k;
        v.boolValue = b;
        return v;
    }

    Value parseNumber() {
        size_t start = pos_;
        if (!eof() && peek() == '-') ++pos_;
        if (eof()) throw ParseFailure{};
        char c = peek();
        if (c == '0') {
            ++pos_;
            if (!eof() && peek() >= '0' && peek() <= '9') throw ParseFailure{};
        } else if (c >= '1' && c <= '9') {
            while (!eof() && peek() >= '0' && peek() <= '9') ++pos_;
        } else {
            throw ParseFailure{};
        }
        if (!eof() && peek() == '.') {
            ++pos_;
            if (eof() || !(peek() >= '0' && peek() <= '9')) throw ParseFailure{};
            while (!eof() && peek() >= '0' && peek() <= '9') ++pos_;
        }
        if (!eof() && (peek() == 'e' || peek() == 'E')) {
            ++pos_;
            if (!eof() && (peek() == '+' || peek() == '-')) ++pos_;
            if (eof() || !(peek() >= '0' && peek() <= '9')) throw ParseFailure{};
            while (!eof() && peek() >= '0' && peek() <= '9') ++pos_;
        }
        Value v;
        v.kind = Value::Kind::Number;
        v.numberText = std::string(input_.substr(start, pos_ - start));
        return v;
    }

    static void appendUtf8(std::string& out, uint32_t cp) {
        if (cp <= 0x7F) {
            out.push_back(static_cast<char>(cp));
        } else if (cp <= 0x7FF) {
            out.push_back(static_cast<char>(0xC0 | (cp >> 6)));
            out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
        } else if (cp <= 0xFFFF) {
            out.push_back(static_cast<char>(0xE0 | (cp >> 12)));
            out.push_back(static_cast<char>(0x80 | ((cp >> 6) & 0x3F)));
            out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
        } else {
            out.push_back(static_cast<char>(0xF0 | (cp >> 18)));
            out.push_back(static_cast<char>(0x80 | ((cp >> 12) & 0x3F)));
            out.push_back(static_cast<char>(0x80 | ((cp >> 6) & 0x3F)));
            out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
        }
    }

    uint32_t parseHex4() {
        uint32_t v = 0;
        for (int i = 0; i < 4; ++i) {
            if (eof()) throw ParseFailure{};
            char c = get();
            v <<= 4;
            if (c >= '0' && c <= '9') v |= static_cast<uint32_t>(c - '0');
            else if (c >= 'a' && c <= 'f') v |= static_cast<uint32_t>(c - 'a' + 10);
            else if (c >= 'A' && c <= 'F') v |= static_cast<uint32_t>(c - 'A' + 10);
            else throw ParseFailure{};
        }
        return v;
    }

    std::string parseString() {
        if (get() != '"') throw ParseFailure{};
        std::string out;
        while (true) {
            if (eof()) throw ParseFailure{};
            unsigned char c = static_cast<unsigned char>(get());
            if (c == '"') break;
            if (c == '\\') {
                if (eof()) throw ParseFailure{};
                char e = get();
                switch (e) {
                    case '"': out.push_back('"'); break;
                    case '\\': out.push_back('\\'); break;
                    case '/': out.push_back('/'); break;
                    case 'b': out.push_back('\b'); break;
                    case 'f': out.push_back('\f'); break;
                    case 'n': out.push_back('\n'); break;
                    case 'r': out.push_back('\r'); break;
                    case 't': out.push_back('\t'); break;
                    case 'u': {
                        uint32_t cp = parseHex4();
                        if (cp >= 0xD800 && cp <= 0xDBFF) {
                            if (pos_ + 1 >= input_.size() || input_[pos_] != '\\' || input_[pos_ + 1] != 'u') {
                                // Unpaired high surrogate: preserve as invalid marker
                                appendUtf8(out, cp);
                            } else {
                                pos_ += 2;
                                uint32_t low = parseHex4();
                                if (low >= 0xDC00 && low <= 0xDFFF) {
                                    uint32_t full = 0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00);
                                    appendUtf8(out, full);
                                } else {
                                    appendUtf8(out, cp);
                                    appendUtf8(out, low);
                                }
                            }
                        } else {
                            appendUtf8(out, cp);
                        }
                        break;
                    }
                    default: throw ParseFailure{};
                }
            } else {
                if (c < 0x20) throw ParseFailure{};
                out.push_back(static_cast<char>(c));
            }
        }
        return out;
    }

    Value parseArray() {
        Value v;
        v.kind = Value::Kind::Array;
        if (get() != '[') throw ParseFailure{};
        skipWs();
        if (!eof() && peek() == ']') { ++pos_; return v; }
        while (true) {
            skipWs();
            v.array.push_back(std::make_unique<Value>(parseValue()));
            skipWs();
            if (eof()) throw ParseFailure{};
            char c = get();
            if (c == ']') break;
            if (c != ',') throw ParseFailure{};
        }
        return v;
    }

    Value parseObject() {
        Value v;
        v.kind = Value::Kind::Object;
        if (get() != '{') throw ParseFailure{};
        skipWs();
        if (!eof() && peek() == '}') { ++pos_; return v; }
        std::map<std::string, ValuePtr> members;
        while (true) {
            skipWs();
            if (eof() || peek() != '"') throw ParseFailure{};
            std::string key = parseString();
            skipWs();
            if (eof() || get() != ':') throw ParseFailure{};
            skipWs();
            ValuePtr val = std::make_unique<Value>(parseValue());
            members[key] = std::move(val);
            skipWs();
            if (eof()) throw ParseFailure{};
            char c = get();
            if (c == '}') break;
            if (c != ',') throw ParseFailure{};
        }
        for (auto& p : members) {
            v.object.push_back({p.first, std::move(p.second)});
        }
        return v;
    }
};

// Convert UTF-8 string to UTF-16 code units for comparison
std::u16string toUtf16(const std::string& s) {
    std::u16string out;
    size_t i = 0;
    while (i < s.size()) {
        unsigned char c = static_cast<unsigned char>(s[i]);
        uint32_t cp = 0;
        int len = 0;
        if (c < 0x80) { cp = c; len = 1; }
        else if ((c & 0xE0) == 0xC0) { cp = c & 0x1F; len = 2; }
        else if ((c & 0xF0) == 0xE0) { cp = c & 0x0F; len = 3; }
        else if ((c & 0xF8) == 0xF0) { cp = c & 0x07; len = 4; }
        else { cp = 0xFFFD; len = 1; }
        if (i + len > s.size()) { cp = 0xFFFD; len = 1; }
        else {
            for (int k = 1; k < len; ++k) {
                unsigned char cc = static_cast<unsigned char>(s[i + k]);
                if ((cc & 0xC0) != 0x80) { cp = 0xFFFD; len = 1; break; }
                cp = (cp << 6) | (cc & 0x3F);
            }
        }
        i += len;
        if (cp >= 0x10000) {
            cp -= 0x10000;
            out.push_back(static_cast<char16_t>(0xD800 + (cp >> 10)));
            out.push_back(static_cast<char16_t>(0xDC00 + (cp & 0x3FF)));
        } else {
            out.push_back(static_cast<char16_t>(cp));
        }
    }
    return out;
}

void printStringEscaped(std::string& out, const std::string& s) {
    out.push_back('"');
    size_t i = 0;
    while (i < s.size()) {
        unsigned char c = static_cast<unsigned char>(s[i]);
        if (c == '"') { out += "\\\""; ++i; }
        else if (c == '\\') { out += "\\\\"; ++i; }
        else if (c == '\n') { out += "\\n"; ++i; }
        else if (c == '\t') { out += "\\t"; ++i; }
        else if (c == '\r') { out += "\\r"; ++i; }
        else if (c < 0x20) {
            char buf[8];
            std::snprintf(buf, sizeof(buf), "\\u%04x", c);
            out += buf;
            ++i;
        } else if (c < 0x80) {
            out.push_back(static_cast<char>(c));
            ++i;
        } else {
            // Decode UTF-8 sequence
            uint32_t cp = 0;
            int len = 0;
            if ((c & 0xE0) == 0xC0) { cp = c & 0x1F; len = 2; }
            else if ((c & 0xF0) == 0xE0) { cp = c & 0x0F; len = 3; }
            else if ((c & 0xF8) == 0xF0) { cp = c & 0x07; len = 4; }
            else {
                // Invalid byte
                out += "\\ufffd";
                ++i;
                continue;
            }
            bool valid = (i + len <= s.size());
            if (valid) {
                for (int k = 1; k < len; ++k) {
                    unsigned char cc = static_cast<unsigned char>(s[i + k]);
                    if ((cc & 0xC0) != 0x80) { valid = false; break; }
                    cp = (cp << 6) | (cc & 0x3F);
                }
            }
            if (!valid) {
                out += "\\ufffd";
                ++i;
                continue;
            }
            // Check for surrogate range (shouldn't happen from valid UTF-8 but be safe)
            if (cp >= 0xD800 && cp <= 0xDFFF) {
                char buf[8];
                std::snprintf(buf, sizeof(buf), "\\u%04x", cp);
                out += buf;
            } else if (cp > 0x10FFFF) {
                out += "\\ufffd";
            } else {
                out.append(s, i, len);
            }
            i += len;
        }
    }
    out.push_back('"');
}

void printValue(std::string& out, const Value& v, int indent) {
    std::string pad(static_cast<size_t>(indent * 2), ' ');
    std::string padInner(static_cast<size_t>((indent + 1) * 2), ' ');
    switch (v.kind) {
        case Value::Kind::Null: out += "null"; break;
        case Value::Kind::Bool: out += v.boolValue ? "true" : "false"; break;
        case Value::Kind::Number: out += v.numberText; break;
        case Value::Kind::String: printStringEscaped(out, v.stringValue); break;
        case Value::Kind::Array: {
            if (v.array.empty()) { out += "[]"; break; }
            out += "[\n";
            for (size_t i = 0; i < v.array.size(); ++i) {
                out += padInner;
                printValue(out, *v.array[i], indent + 1);
                if (i + 1 < v.array.size()) out += ",";
                out += "\n";
            }
            out += pad;
            out += "]";
            break;
        }
        case Value::Kind::Object: {
            if (v.object.empty()) { out += "{}"; break; }
            out += "{\n";
            for (size_t i = 0; i < v.object.size(); ++i) {
                out += padInner;
                printStringEscaped(out, v.object[i].first);
                out += ": ";
                printValue(out, *v.object[i].second, indent + 1);
                if (i + 1 < v.object.size()) out += ",";
                out += "\n";
            }
            out += pad;
            out += "}";
            break;
        }
    }
}

} // namespace

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::string input((std::istreambuf_iterator<char>(std::cin)),
                      std::istreambuf_iterator<char>());
    try {
        Parser p(input);
        Value v = p.parse();
        std::string out;
        printValue(out, v, 0);
        out += "\n";
        std::cout << out;
    } catch (const ParseFailure&) {
        std::cout << "ERR\n";
    } catch (...) {
        std::cout << "ERR\n";
    }
    return 0;
}
