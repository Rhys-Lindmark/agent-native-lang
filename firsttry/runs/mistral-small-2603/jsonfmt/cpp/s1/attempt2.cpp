#include <algorithm>
#include <array>
#include <charconv>
#include <cstdint>
#include <cstdio>
#include <iomanip>
#include <iostream>
#include <limits>
#include <string>
#include <string_view>
#include <type_traits>
#include <unordered_map>
#include <vector>

namespace json {

enum class Type : uint8_t {
    Null,
    Bool,
    Number,
    String,
    Array,
    Object
};

struct Value;

using Object = std::vector<std::pair<std::string, Value>>;
using Array  = std::vector<Value>;

struct Value {
    Type type;
    union {
        bool         boolean;
        double       number;
        std::string  string;
        Array        array;
        Object       object;
    };
    // For number, we store the original raw text
    std::string_view number_text;

    Value() : type(Type::Null) {}
    Value(bool b) : type(Type::Bool), boolean(b) {}
    Value(double n, std::string_view txt) : type(Type::Number), number(n), number_text(txt) {}
    Value(std::string s) : type(Type::String), string(std::move(s)) {}
    Value(Array a) : type(Type::Array), array(std::move(a)) {}
    Value(Object o) : type(Type::Object), object(std::move(o)) {}

    ~Value() {
        switch (type) {
            case Type::String:  string.~basic_string(); break;
            case Type::Array:   array.~vector(); break;
            case Type::Object:  object.~vector(); break;
            default: break;
        }
    }

    // Non-copyable, movable
    Value(const Value&) = delete;
    Value& operator=(const Value&) = delete;
    Value(Value&& v) noexcept : type(v.type) {
        switch (type) {
            case Type::Null:   break;
            case Type::Bool:   boolean = v.boolean; break;
            case Type::Number: number = v.number; number_text = v.number_text; break;
            case Type::String: new (&string) std::string(std::move(v.string)); break;
            case Type::Array:  new (&array) Array(std::move(v.array)); break;
            case Type::Object: new (&object) Object(std::move(v.object)); break;
        }
        v.type = Type::Null;
    }
    Value& operator=(Value&& v) noexcept {
        this->~Value();
        switch (v.type) {
            case Type::Null:   new (this) Value(); break;
            case Type::Bool:   new (this) Value(v.boolean); break;
            case Type::Number: new (this) Value(v.number, v.number_text); break;
            case Type::String: new (this) Value(std::move(v.string)); break;
            case Type::Array:  new (this) Value(std::move(v.array)); break;
            case Type::Object: new (this) Value(std::move(v.object)); break;
        }
        v.type = Type::Null;
        return *this;
    }
};

// State for parser
class Parser {
    std::string_view sv;
    size_t pos = 0;

    static inline bool isxdigit(char c) {
        return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') || (c >= 'A' && c <= 'F');
    }

    static inline int hexval(char c) {
        if (c >= '0' && c <= '9') return c - '0';
        if (c >= 'a' && c <= 'f') return c - 'a' + 10;
        if (c >= 'A' && c <= 'F') return c - 'A' + 10;
        return 0;
    }

public:
    explicit Parser(std::string_view s) : sv(s) {}

    // Skip whitespace
    void ws() {
        while (pos < sv.size() && (sv[pos] == ' ' || sv[pos] == '\t' || sv[pos] == '\r' || sv[pos] == '\n'))
            ++pos;
    }

    // Expect a character
    bool expect(char c) {
        ws();
        if (pos < sv.size() && sv[pos] == c) {
            ++pos;
            return true;
        }
        return false;
    }

    // Parse value
    bool parse(Value& out) {
        ws();
        if (pos >= sv.size()) return false; // empty input
        switch (sv[pos]) {
            case 'n': return parse_null(out);
            case 't': return parse_true(out);
            case 'f': return parse_false(out);
            case '"': return parse_string(out);
            case '[': return parse_array(out);
            case '{': return parse_object(out);
            case '-':
            case '0':
            case '1':
            case '2':
            case '3':
            case '4':
            case '5':
            case '6':
            case '7':
            case '8':
            case '9': return parse_number(out);
            default: return false;
        }
    }

    bool parse_null(Value& out) {
        if (sv.substr(pos, 4) == "null") {
            pos += 4;
            out = Value(false); // type Null, boolean false is placeholder
            out.type = Type::Null;
            return true;
        }
        return false;
    }

    bool parse_true(Value& out) {
        if (sv.substr(pos, 4) == "true") {
            pos += 4;
            out = Value(true);
            return true;
        }
        return false;
    }

    bool parse_false(Value& out) {
        if (sv.substr(pos, 5) == "false") {
            pos += 5;
            out = Value(false);
            return true;
        }
        return false;
    }

    // Parse number
    bool parse_number(Value& out) {
        size_t start = pos;
        bool has_digits = false;
        bool has_dot = false;
        bool has_exp = false;

        if (sv[pos] == '-') ++pos;

        // Integer part
        if (pos < sv.size() && sv[pos] == '0') {
            ++pos;
            has_digits = true;
        } else {
            while (pos < sv.size() && isdigit(sv[pos])) { ++pos; has_digits = true; }
        }

        // Fraction part
        if (pos < sv.size() && sv[pos] == '.') {
            has_dot = true;
            ++pos;
            if (pos >= sv.size() || !isdigit(sv[pos])) return false; // must have digits
            while (pos < sv.size() && isdigit(sv[pos])) ++pos;
        }

        // Exponent
        if (pos < sv.size() && (sv[pos] == 'e' || sv[pos] == 'E')) {
            has_exp = true;
            ++pos;
            if (pos < sv.size() && (sv[pos] == '+' || sv[pos] == '-')) ++pos;
            if (pos >= sv.size() || !isdigit(sv[pos])) return false;
            while (pos < sv.size() && isdigit(sv[pos])) ++pos;
        }

        if (!has_digits) return false;

        // Disallow leading zero unless just "0"
        if (has_digits && start+1 < pos && sv[start] == '0' && isdigit(sv[start+1])) return false;

        // Disallow ".5" or "1."
        if (!has_digits) return false; // redundant
        if (has_dot && start+1 == pos) return false; // starts with '.' after -
        if (sv.substr(start, pos - start) == ".") return false;
        if (sv.substr(start, pos - start) == "-.") return false;

        // Parse number text and value
        std::string_view num_txt = sv.substr(start, pos - start);
        double num;
        auto res = std::from_chars(num_txt.begin(), num_txt.end(), num);
        if (res.ec != std::errc() || res.ptr != num_txt.end()) return false;

        out = Value(num, num_txt);
        return true;
    }

    // Parse string
    bool parse_string(Value& out) {
        if (sv[pos] != '"') return false;
        ++pos;
        std::string str;
        bool valid = true;
        while (pos < sv.size() && sv[pos] != '"') {
            char c = sv[pos++];
            if (c == '\\') {
                if (pos >= sv.size()) { valid = false; break; }
                c = sv[pos++];
                switch (c) {
                    case '"': str += '"'; break;
                    case '\\': str += '\\'; break;
                    case '/': str += '/'; break;
                    case 'b': str += '\b'; break;
                    case 'f': str += '\f'; break;
                    case 'n': str += '\n'; break;
                    case 'r': str += '\r'; break;
                    case 't': str += '\t'; break;
                    case 'u': {
                        uint32_t cp = 0;
                        bool ok = true;
                        for (int i = 0; i < 4; ++i) {
                            if (pos >= sv.size() || !isxdigit(sv[pos])) { ok = false; break; }
                            cp = cp * 16 + hexval(sv[pos++]);
                        }
                        if (!ok) { valid = false; break; }
                        // Handle surrogate pairs later
                        if (cp >= 0xD800 && cp <= 0xDBFF) {
                            // High surrogate, expect low
                            if (pos + 5 >= sv.size() || sv[pos] != '\\' || sv[pos+1] != 'u') { valid = false; break; }
                            uint32_t low = 0;
                            for (int i = 0; i < 4; ++i) {
                                if (pos+2+i >= sv.size() || !isxdigit(sv[pos+2+i])) { ok = false; break; }
                                low = low * 16 + hexval(sv[pos+2+i]);
                            }
                            if (!ok || low < 0xDC00 || low > 0xDFFF) { valid = false; break; }
                            cp = 0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00);
                            pos += 6;
                        } else if (cp >= 0xDC00 && cp <= 0xDFFF) {
                            // Unpaired low surrogate
                            valid = false; break;
                        }
                        // Append UTF-8
                        if (cp <= 0x7F) str += static_cast<char>(cp);
                        else if (cp <= 0x7FF) {
                            str += static_cast<char>(0xC0 | (cp >> 6));
                            str += static_cast<char>(0x80 | (cp & 0x3F));
                        } else if (cp <= 0xFFFF) {
                            str += static_cast<char>(0xE0 | (cp >> 12));
                            str += static_cast<char>(0x80 | ((cp >> 6) & 0x3F));
                            str += static_cast<char>(0x80 | (cp & 0x3F));
                        } else {
                            str += static_cast<char>(0xF0 | (cp >> 18));
                            str += static_cast<char>(0x80 | ((cp >> 12) & 0x3F));
                            str += static_cast<char>(0x80 | ((cp >> 6) & 0x3F));
                            str += static_cast<char>(0x80 | (cp & 0x3F));
                        }
                        break;
                    }
                    default:
                        // Invalid escape
                        valid = false; break;
                }
            } else {
                // Control characters not allowed
                if (static_cast<unsigned char>(c) < 0x20) {
                    valid = false; break;
                }
                str += c;
            }
        }
        if (!valid || pos >= sv.size() || sv[pos] != '"') return false;
        ++pos;
        out = Value(std::move(str));
        return true;
    }

    bool parse_array(Value& out) {
        if (!expect('[')) return false;
        Array arr;
        ws();
        if (expect(']')) {
            out = Value(std::move(arr));
            return true;
        }
        while (true) {
            Value elem;
            if (!parse(elem)) return false;
            arr.emplace_back(std::move(elem));
            ws();
            if (expect(']')) {
                out = Value(std::move(arr));
                return true;
            }
            if (!expect(',')) return false;
            // Trailing comma is invalid
            ws();
            if (expect(']')) return false; // trailing comma
        }
    }

    bool parse_object(Value& out) {
        if (!expect('{')) return false;
        Object obj;
        ws();
        if (expect('}')) {
            out = Value(std::move(obj));
            return true;
        }
        while (true) {
            Value key_val;
            if (!parse_string(key_val)) return false;
            if (key_val.type != Type::String) return false;
            std::string key = std::move(key_val.string);
            ws();
            if (!expect(':')) return false;
            Value val;
            if (!parse(val)) return false;
            // Last value wins
            obj.emplace_back(std::move(key), std::move(val));
            ws();
            if (expect('}')) {
                out = Value(std::move(obj));
                return true;
            }
            if (!expect(',')) return false;
            ws();
            if (expect('}')) return false; // trailing comma
        }
    }

    size_t get_pos() const { return pos; }
    size_t get_size() const { return sv.size(); }
};

} // namespace json

// Canonical output
namespace canonical {

static void print_string(std::ostream& os, std::string_view s) {
    os << '"';
    for (char c : s) {
        switch (c) {
            case '"': os << "\\\""; break;
            case '\\': os << "\\\\"; break;
            case '\n': os << "\\n"; break;
            case '\r': os << "\\r"; break;
            case '\t': os << "\\t"; break;
            default:
                if (static_cast<unsigned char>(c) < 0x20) {
                    os << "\\u" << std::setw(4) << std::setfill('0') << std::hex << static_cast<int>(static_cast<unsigned char>(c));
                } else {
                    os << c;
                }
                break;
        }
    }
    os << '"';
}

static void print_value(std::ostream& os, const json::Value& v, int indent);

static void print_array(std::ostream& os, const json::Array& arr, int indent) {
    if (arr.empty()) {
        os << "[]";
        return;
    }
    os << "[\n";
    for (size_t i = 0; i < arr.size(); ++i) {
        os << std::string(indent + 2, ' ');
        print_value(os, arr[i], indent + 2);
        if (i + 1 < arr.size()) os << ",";
        os << "\n";
    }
    os << std::string(indent, ' ') << "]";
}

static void print_object(std::ostream& os, const json::Object& obj, int indent) {
    if (obj.empty()) {
        os << "{}";
        return;
    }
    // Sort keys by UTF-16 code units (code points)
    std::vector<std::pair<std::string_view, const json::Value*>> items;
    for (const auto& p : obj) items.emplace_back(p.first, &p.second);
    std::sort(items.begin(), items.end(), [](const auto& a, const auto& b) {
        auto u16_a = std::u16string_view(reinterpret_cast<const char16_t*>(a.first.data()), a.first.size() / 2);
        auto u16_b = std::u16string_view(reinterpret_cast<const char16_t*>(b.first.data()), b.first.size() / 2);
        return u16_a < u16_b;
    });
    os << "{\n";
    for (size_t i = 0; i < items.size(); ++i) {
        os << std::string(indent + 2, ' ');
        print_string(os, items[i].first);
        os << ": ";
        print_value(os, *items[i].second, indent + 2);
        if (i + 1 < items.size()) os << ",";
        os << "\n";
    }
    os << std::string(indent, ' ') << "}";
}

static void print_value(std::ostream& os, const json::Value& v, int indent) {
    switch (v.type) {
        case json::Type::Null:
            os << "null";
            break;
        case json::Type::Bool:
            os << (v.boolean ? "true" : "false");
            break;
        case json::Type::Number:
            os << v.number_text;
            break;
        case json::Type::String:
            print_string(os, v.string);
            break;
        case json::Type::Array:
            print_array(os, v.array, indent);
            break;
        case json::Type::Object:
            print_object(os, v.object, indent);
            break;
    }
}

} // namespace canonical

static std::string read_all_stdin() {
    std::ios::sync_with_stdio(false);
    std::string s;
    std::string tmp;
    tmp.resize(4096);
    while (std::cin.good()) {
        std::cin.read(&tmp[0], tmp.size());
        s.append(tmp.data(), std::cin.gcount());
    }
    return s;
}

int main() {
    std::string src = read_all_stdin();
    json::Value root;
    json::Parser parser(src);
    if (!parser.parse(root)) {
        std::cout << "ERR\n";
        return 0;
    }
    // Must consume all input
    if (parser.get_pos() != parser.get_size()) {
        std::cout << "ERR\n";
        return 0;
    }
    canonical::print_value(std::cout, root, 0);
    std::cout << '\n';
    return 0;
}
