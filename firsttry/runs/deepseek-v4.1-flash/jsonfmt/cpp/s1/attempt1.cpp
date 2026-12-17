#include <algorithm>
#include <cstdint>
#include <iostream>
#include <string>
#include <string_view>
#include <unordered_map>
#include <utility>
#include <vector>

namespace {

struct ParseError {};

struct Value {
    enum Kind { Object, Array, String, Number, Bool, Null } kind;
    std::vector<std::pair<std::u16string, Value>> obj; // sorted later
    std::vector<Value> arr;
    std::u16string str;
    std::string num;
    bool b = false;
};

class Parser {
public:
    explicit Parser(std::string_view s) : s_(s) {}

    Value parseDocument() {
        skipWs();
        Value v = parseValue();
        skipWs();
        if (pos_ != s_.size()) throw ParseError{};
        return v;
    }

private:
    std::string_view s_;
    size_t pos_ = 0;

    char peek() const { return pos_ < s_.size() ? s_[pos_] : '\0'; }
    char get() {
        if (pos_ >= s_.size()) throw ParseError{};
        return s_[pos_++];
    }
    bool eof() const { return pos_ >= s_.size(); }

    void skipWs() {
        while (pos_ < s_.size()) {
            char c = s_[pos_];
            if (c == ' ' || c == '\t' || c == '\r' || c == '\n') ++pos_;
            else break;
        }
    }

    Value parseValue() {
        if (eof()) throw ParseError{};
        char c = peek();
        switch (c) {
            case '{': return parseObject();
            case '[': return parseArray();
            case '"': {
                Value v; v.kind = Value::String; v.str = parseString();
                return v;
            }
            case 't': return parseLiteral("true", Value::Bool, true);
            case 'f': return parseLiteral("false", Value::Bool, false);
            case 'n': return parseLiteral("null", Value::Null, false);
            default:
                if (c == '-' || (c >= '0' && c <= '9')) return parseNumber();
                throw ParseError{};
        }
    }

    Value parseLiteral(const char* lit, Value::Kind k, bool b) {
        size_t len = std::char_traits<char>::length(lit);
        if (s_.substr(pos_, len) != std::string_view(lit, len)) throw ParseError{};
        pos_ += len;
        Value v; v.kind = k; v.b = b;
        return v;
    }

    Value parseNumber() {
        size_t start = pos_;
        if (peek() == '-') ++pos_;
        if (eof()) throw ParseError{};
        if (peek() == '0') {
            ++pos_;
        } else if (peek() >= '1' && peek() <= '9') {
            while (!eof() && peek() >= '0' && peek() <= '9') ++pos_;
        } else {
            throw ParseError{};
        }
        if (!eof() && peek() == '.') {
            ++pos_;
            if (eof() || !(peek() >= '0' && peek() <= '9')) throw ParseError{};
            while (!eof() && peek() >= '0' && peek() <= '9') ++pos_;
        }
        if (!eof() && (peek() == 'e' || peek() == 'E')) {
            ++pos_;
            if (!eof() && (peek() == '+' || peek() == '-')) ++pos_;
            if (eof() || !(peek() >= '0' && peek() <= '9')) throw ParseError{};
            while (!eof() && peek() >= '0' && peek() <= '9') ++pos_;
        }
        Value v; v.kind = Value::Number;
        v.num = std::string(s_.substr(start, pos_ - start));
        return v;
    }

    static int hexVal(char c) {
        if (c >= '0' && c <= '9') return c - '0';
        if (c >= 'a' && c <= 'f') return c - 'a' + 10;
        if (c >= 'A' && c <= 'F') return c - 'A' + 10;
        return -1;
    }

    uint32_t parseHex4() {
        if (pos_ + 4 > s_.size()) throw ParseError{};
        uint32_t v = 0;
        for (int i = 0; i < 4; ++i) {
            int h = hexVal(s_[pos_ + i]);
            if (h < 0) throw ParseError{};
            v = (v << 4) | uint32_t(h);
        }
        pos_ += 4;
        return v;
    }

    std::u16string parseString() {
        if (get() != '"') throw ParseError{};
        std::u16string out;
        while (true) {
            if (eof()) throw ParseError{};
            unsigned char c = (unsigned char)get();
            if (c == '"') break;
            if (c == '\\') {
                if (eof()) throw ParseError{};
                char e = get();
                switch (e) {
                    case '"': out.push_back(u'"'); break;
                    case '\\': out.push_back(u'\\'); break;
                    case '/': out.push_back(u'/'); break;
                    case 'b': out.push_back(u'\b'); break;
                    case 'f': out.push_back(u'\f'); break;
                    case 'n': out.push_back(u'\n'); break;
                    case 'r': out.push_back(u'\r'); break;
                    case 't': out.push_back(u'\t'); break;
                    case 'u': {
                        uint32_t cp = parseHex4();
                        if (cp >= 0xD800 && cp <= 0xDBFF) {
                            if (pos_ + 1 < s_.size() && s_[pos_] == '\\' && s_[pos_+1] == 'u') {
                                pos_ += 2;
                                uint32_t lo = parseHex4();
                                if (lo >= 0xDC00 && lo <= 0xDFFF) {
                                    uint32_t full = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00);
                                    out.push_back((char16_t)(0xD800 + ((full - 0x10000) >> 10)));
                                    out.push_back((char16_t)(0xDC00 + ((full - 0x10000) & 0x3FF)));
                                } else {
                                    // unpaired high surrogate; keep it, then process lo as separate escape? 
                                    // Per JSON spec, a high surrogate not followed by low is invalid? Actually RFC allows any \uXXXX.
                                    // We'll store high surrogate as-is, and then we consumed a \uXXXX that isn't low.
                                    // Treat as unpaired high + the parsed lo as its own UTF-16 unit (could be another surrogate or normal).
                                    out.push_back((char16_t)cp);
                                    out.push_back((char16_t)lo);
                                }
                            } else {
                                out.push_back((char16_t)cp);
                            }
                        } else {
                            out.push_back((char16_t)cp);
                        }
                        break;
                    }
                    default: throw ParseError{};
                }
            } else if (c < 0x20) {
                throw ParseError{};
            } else if (c < 0x80) {
                out.push_back((char16_t)c);
            } else {
                // UTF-8 multibyte
                int extra;
                uint32_t cp;
                if ((c & 0xE0) == 0xC0) { extra = 1; cp = c & 0x1F; }
                else if ((c & 0xF0) == 0xE0) { extra = 2; cp = c & 0x0F; }
                else if ((c & 0xF8) == 0xF0) { extra = 3; cp = c & 0x07; }
                else throw ParseError{};
                for (int i = 0; i < extra; ++i) {
                    if (eof()) throw ParseError{};
                    unsigned char cc = (unsigned char)get();
                    if ((cc & 0xC0) != 0x80) throw ParseError{};
                    cp = (cp << 6) | (cc & 0x3F);
                }
                // validate range
                if (extra == 1 && cp < 0x80) throw ParseError{};
                if (extra == 2 && cp < 0x800) throw ParseError{};
                if (extra == 3 && cp < 0x10000) throw ParseError{};
                if (cp > 0x10FFFF) throw ParseError{};
                if (cp >= 0xD800 && cp <= 0xDFFF) throw ParseError{};
                if (cp >= 0x10000) {
                    cp -= 0x10000;
                    out.push_back((char16_t)(0xD800 + (cp >> 10)));
                    out.push_back((char16_t)(0xDC00 + (cp & 0x3FF)));
                } else {
                    out.push_back((char16_t)cp);
                }
            }
        }
        return out;
    }

    Value parseObject() {
        if (get() != '{') throw ParseError{};
        Value v; v.kind = Value::Object;
        skipWs();
        if (!eof() && peek() == '}') { ++pos_; return v; }
        std::vector<std::pair<std::u16string, Value>> members;
        while (true) {
            skipWs();
            if (eof() || peek() != '"') throw ParseError{};
            std::u16string key = parseString();
            skipWs();
            if (eof() || get() != ':') throw ParseError{};
            skipWs();
            Value val = parseValue();
            members.emplace_back(std::move(key), std::move(val));
            skipWs();
            if (eof()) throw ParseError{};
            char c = get();
            if (c == ',') continue;
            if (c == '}') break;
            throw ParseError{};
        }
        // last wins
        std::sort(members.begin(), members.end(), [](const auto& a, const auto& b) {
            return a.first < b.first;
        });
        for (size_t i = 0; i < members.size(); ) {
            size_t j = i + 1;
            while (j < members.size() && members[j].first == members[i].first) ++j;
            v.obj.push_back(std::move(members[j-1]));
            i = j;
        }
        return v;
    }

    Value parseArray() {
        if (get() != '[') throw ParseError{};
        Value v; v.kind = Value::Array;
        skipWs();
        if (!eof() && peek() == ']') { ++pos_; return v; }
        while (true) {
            skipWs();
            v.arr.push_back(parseValue());
            skipWs();
            if (eof()) throw ParseError{};
            char c = get();
            if (c == ',') continue;
            if (c == ']') break;
            throw ParseError{};
        }
        return v;
    }
};

void appendUtf8(std::string& out, uint32_t cp) {
    if (cp < 0x80) {
        out.push_back((char)cp);
    } else if (cp < 0x800) {
        out.push_back((char)(0xC0 | (cp >> 6)));
        out.push_back((char)(0x80 | (cp & 0x3F)));
    } else if (cp < 0x10000) {
        out.push_back((char)(0xE0 | (cp >> 12)));
        out.push_back((char)(0x80 | ((cp >> 6) & 0x3F)));
        out.push_back((char)(0x80 | (cp & 0x3F)));
    } else {
        out.push_back((char)(0xF0 | (cp >> 18)));
        out.push_back((char)(0x80 | ((cp >> 12) & 0x3F)));
        out.push_back((char)(0x80 | ((cp >> 6) & 0x3F)));
        out.push_back((char)(0x80 | (cp & 0x3F)));
    }
}

void encodeString(std::string& out, const std::u16string& s) {
    out.push_back('"');
    for (size_t i = 0; i < s.size(); ++i) {
        char16_t c = s[i];
        if (c == u'"') out += "\\\"";
        else if (c == u'\\') out += "\\\\";
        else if (c == u'\n') out += "\\n";
        else if (c == u'\t') out += "\\t";
        else if (c == u'\r') out += "\\r";
        else if (c < 0x20) {
            char buf[8];
            std::snprintf(buf, sizeof(buf), "\\u%04x", (unsigned)c);
            out += buf;
        } else if (c >= 0xD800 && c <= 0xDBFF) {
            if (i + 1 < s.size() && s[i+1] >= 0xDC00 && s[i+1] <= 0xDFFF) {
                uint32_t cp = 0x10000 + ((uint32_t)(c - 0xD800) << 10) + (s[i+1] - 0xDC00);
                appendUtf8(out, cp);
                ++i;
            } else {
                char buf[8];
                std::snprintf(buf, sizeof(buf), "\\u%04x", (unsigned)c);
                out += buf;
            }
        } else if (c >= 0xDC00 && c <= 0xDFFF) {
            char buf[8];
            std::snprintf(buf, sizeof(buf), "\\u%04x", (unsigned)c);
            out += buf;
        } else {
            appendUtf8(out, c);
        }
    }
    out.push_back('"');
}

void printValue(std::string& out, const Value& v, int indent) {
    switch (v.kind) {
        case Value::Object:
            if (v.obj.empty()) { out += "{}"; return; }
            out += "{\n";
            for (size_t i = 0; i < v.obj.size(); ++i) {
                out.append((indent + 1) * 2, ' ');
                encodeString(out, v.obj[i].first);
                out += ": ";
                printValue(out, v.obj[i].second, indent + 1);
                if (i + 1 < v.obj.size()) out += ',';
                out += '\n';
            }
            out.append(indent * 2, ' ');
            out += '}';
            return;
        case Value::Array:
            if (v.arr.empty()) { out += "[]"; return; }
            out += "[\n";
            for (size_t i = 0; i < v.arr.size(); ++i) {
                out.append((indent + 1) * 2, ' ');
                printValue(out, v.arr[i], indent + 1);
                if (i + 1 < v.arr.size()) out += ',';
                out += '\n';
            }
            out.append(indent * 2, ' ');
            out += ']';
            return;
        case Value::String:
            encodeString(out, v.str);
            return;
        case Value::Number:
            out += v.num;
            return;
        case Value::Bool:
            out += v.b ? "true" : "false";
            return;
        case Value::Null:
            out += "null";
            return;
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
        Value v = p.parseDocument();
        std::string out;
        printValue(out, v, 0);
        out += '\n';
        std::cout << out;
    } catch (ParseError&) {
        std::cout << "ERR\n";
    }
    return 0;
}
