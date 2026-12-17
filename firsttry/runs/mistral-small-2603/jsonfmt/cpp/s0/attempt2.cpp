#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <algorithm>
#include <cctype>
#include <charconv>
#include <climits>
#include <cstdint>
#include <iomanip>
#include <sstream>
#include <stdexcept>

using namespace std;

enum class TokenType {
    BEGIN_OBJECT,
    END_OBJECT,
    BEGIN_ARRAY,
    END_ARRAY,
    STRING,
    NUMBER,
    TRUE,
    FALSE,
    NULL_,
    COMMA,
    COLON,
    END
};

struct Token {
    TokenType type;
    string value;
    size_t pos;
};

class JSONParser {
private:
    string input;
    size_t pos = 0;
    vector<Token> tokens;
    bool error = false;

    void skipWhitespace() {
        while (pos < input.size() && isspace(input[pos])) {
            pos++;
        }
    }

    char peek() {
        skipWhitespace();
        if (pos >= input.size()) return '\0';
        return input[pos];
    }

    char consume() {
        skipWhitespace();
        if (pos >= input.size()) return '\0';
        return input[pos++];
    }

    Token nextToken() {
        skipWhitespace();
        if (pos >= input.size()) {
            return {TokenType::END, "", pos};
        }

        char c = input[pos];

        switch (c) {
            case '{': pos++; return {TokenType::BEGIN_OBJECT, "{", pos-1};
            case '}': pos++; return {TokenType::END_OBJECT, "}", pos-1};
            case '[': pos++; return {TokenType::BEGIN_ARRAY, "[", pos-1};
            case ']': pos++; return {TokenType::END_ARRAY, "]", pos-1};
            case ',': pos++; return {TokenType::COMMA, ",", pos-1};
            case ':': pos++; return {TokenType::COLON, ":", pos-1};
            case '"': {
                pos++;
                string str;
                size_t start = pos;
                bool escape = false;
                while (pos < input.size()) {
                    c = input[pos++];
                    if (escape) {
                        escape = false;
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
                                if (pos + 4 > input.size()) {
                                    error = true;
                                    return {TokenType::END, "", pos};
                                }
                                string hex = input.substr(pos, 4);
                                pos += 4;
                                try {
                                    int codepoint = stoi(hex, nullptr, 16);
                                    if (codepoint >= 0xD800 && codepoint <= 0xDBFF) {
                                        // High surrogate - need low surrogate
                                        if (pos + 6 > input.size() || input[pos] != '\\' || input[pos+1] != 'u') {
                                            error = true;
                                            return {TokenType::END, "", pos};
                                        }
                                        hex = input.substr(pos+2, 4);
                                        int low = stoi(hex, nullptr, 16);
                                        pos += 6;
                                        if (low < 0xDC00 || low > 0xDFFF) {
                                            error = true;
                                            return {TokenType::END, "", pos};
                                        }
                                        codepoint = 0x10000 + ((codepoint - 0xD800) << 10) + (low - 0xDC00);
                                    }
                                    str += static_cast<char32_t>(codepoint);
                                } catch (...) {
                                    error = true;
                                    return {TokenType::END, "", pos};
                                }
                                break;
                            }
                            default:
                                error = true;
                                return {TokenType::END, "", pos};
                        }
                    } else if (c == '\\') {
                        escape = true;
                    } else if (c == '"') {
                        return {TokenType::STRING, str, start};
                    } else if (c < 0x20) {
                        error = true;
                        return {TokenType::END, "", pos};
                    } else {
                        str += c;
                    }
                }
                error = true;
                return {TokenType::END, "", pos};
            }
            default: {
                if (c == '-' || isdigit(c)) {
                    size_t start = pos;
                    if (c == '-') pos++;
                    if (pos >= input.size() || !isdigit(input[pos])) {
                        error = true;
                        return {TokenType::END, "", pos};
                    }
                    while (pos < input.size() && isdigit(input[pos])) pos++;
                    if (pos < input.size() && input[pos] == '.') {
                        pos++;
                        if (pos >= input.size() || !isdigit(input[pos])) {
                            error = true;
                            return {TokenType::END, "", pos};
                        }
                        while (pos < input.size() && isdigit(input[pos])) pos++;
                    }
                    if (pos < input.size() && (input[pos] == 'e' || input[pos] == 'E')) {
                        pos++;
                        if (pos < input.size() && (input[pos] == '+' || input[pos] == '-')) {
                            pos++;
                        }
                        if (pos >= input.size() || !isdigit(input[pos])) {
                            error = true;
                            return {TokenType::END, "", pos};
                        }
                        while (pos < input.size() && isdigit(input[pos])) pos++;
                    }
                    string num = input.substr(start, pos - start);
                    return {TokenType::NUMBER, num, start};
                } else {
                    size_t start = pos;
                    if (input.compare(pos, 4, "true") == 0) {
                        pos += 4;
                        return {TokenType::TRUE, "true", start};
                    } else if (input.compare(pos, 5, "false") == 0) {
                        pos += 5;
                        return {TokenType::FALSE, "false", start};
                    } else if (input.compare(pos, 4, "null") == 0) {
                        pos += 4;
                        return {TokenType::NULL_, "null", start};
                    } else {
                        error = true;
                        return {TokenType::END, "", pos};
                    }
                }
            }
        }
    }

    void tokenize() {
        while (true) {
            Token token = nextToken();
            if (error) return;
            tokens.push_back(token);
            if (token.type == TokenType::END) break;
        }
    }

    string parseString() {
        Token token = tokens.front();
        tokens.erase(tokens.begin());
        if (token.type != TokenType::STRING) {
            error = true;
            return "";
        }
        return token.value;
    }

    double parseNumber() {
        Token token = tokens.front();
        tokens.erase(tokens.begin());
        if (token.type == TokenType::NUMBER) {
            try {
                return stod(token.value);
            } catch (...) {
                error = true;
                return 0;
            }
        }
        error = true;
        return 0;
    }

    bool parseTrue() {
        Token token = tokens.front();
        tokens.erase(tokens.begin());
        if (token.type != TokenType::TRUE) {
            error = true;
            return false;
        }
        return true;
    }

    bool parseFalse() {
        Token token = tokens.front();
        tokens.erase(tokens.begin());
        if (token.type != TokenType::FALSE) {
            error = true;
            return false;
        }
        return true;
    }

    bool parseNull() {
        Token token = tokens.front();
        tokens.erase(tokens.begin());
        if (token.type != TokenType::NULL_) {
            error = true;
            return false;
        }
        return true;
    }

    string parseValue() {
        Token token = tokens.front();
        switch (token.type) {
            case TokenType::BEGIN_OBJECT: return parseObject();
            case TokenType::BEGIN_ARRAY: return parseArray();
            case TokenType::STRING: return parseString();
            case TokenType::NUMBER: return token.value;
            case TokenType::TRUE: parseTrue(); return "true";
            case TokenType::FALSE: parseFalse(); return "false";
            case TokenType::NULL_: parseNull(); return "null";
            default:
                error = true;
                return "";
        }
    }

    string parseObject() {
        string result;
        tokens.erase(tokens.begin()); // Remove BEGIN_OBJECT
        map<string, string> members;

        while (true) {
            Token token = tokens.front();
            if (token.type == TokenType::END_OBJECT) {
                tokens.erase(tokens.begin());
                break;
            }

            if (token.type != TokenType::STRING) {
                error = true;
                return "";
            }
            string key = token.value;
            tokens.erase(tokens.begin());

            token = tokens.front();
            if (token.type != TokenType::COLON) {
                error = true;
                return "";
            }
            tokens.erase(tokens.begin());

            string value = parseValue();
            members[key] = value;

            token = tokens.front();
            if (token.type == TokenType::COMMA) {
                tokens.erase(tokens.begin());
            } else if (token.type != TokenType::END_OBJECT) {
                error = true;
                return "";
            }
        }

        result = "{\n";
        bool first = true;
        for (const auto& [key, value] : members) {
            if (!first) {
                result += ",\n";
            }
            first = false;
            result += "  \"" + key + "\": " + value;
        }
        if (!first) {
            result += "\n";
        }
        result += "}";
        return result;
    }

    string parseArray() {
        string result;
        tokens.erase(tokens.begin()); // Remove BEGIN_ARRAY

        vector<string> elements;

        while (true) {
            Token token = tokens.front();
            if (token.type == TokenType::END_ARRAY) {
                tokens.erase(tokens.begin());
                break;
            }

            string value = parseValue();
            elements.push_back(value);

            token = tokens.front();
            if (token.type == TokenType::COMMA) {
                tokens.erase(tokens.begin());
            } else if (token.type != TokenType::END_ARRAY) {
                error = true;
                return "";
            }
        }

        result = "[\n";
        for (size_t i = 0; i < elements.size(); i++) {
            if (i > 0) result += ",\n";
            result += "  " + elements[i];
        }
        if (!elements.empty()) {
            result += "\n";
        }
        result += "]";
        return result;
    }

public:
    string parse(const string& input) {
        this->input = input;
        pos = 0;
        tokens.clear();
        error = false;

        tokenize();
        if (error || tokens.empty() || tokens.back().type != TokenType::END) {
            return "ERR";
        }

        tokens.pop_back(); // Remove END token

        if (tokens.empty()) {
            return "ERR";
        }

        string result = parseValue();

        if (!tokens.empty() || error) {
            return "ERR";
        }

        return result;
    }
};

string escapeString(const string& input) {
    string output;
    for (char c : input) {
        switch (c) {
            case '"': output += "\\\""; break;
            case '\\': output += "\\\\"; break;
            case '\n': output += "\\n"; break;
            case '\t': output += "\\t"; break;
            case '\r': output += "\\r"; break;
            default:
                if (static_cast<unsigned char>(c) < 0x20) {
                    stringstream ss;
                    ss << "\\u" << hex << setw(4) << setfill('0') << static_cast<int>(c);
                    output += ss.str();
                } else {
                    output += c;
                }
                break;
        }
    }
    return output;
}

int main() {
    string input;
    getline(cin, input, '\0');
    if (cin.fail() && !cin.eof()) {
        cout << "ERR\n";
        return 0;
    }

    JSONParser parser;
    string result = parser.parse(input);

    if (result == "ERR") {
        cout << "ERR\n";
    } else {
        cout << result << "\n";
    }

    return 0;
}
