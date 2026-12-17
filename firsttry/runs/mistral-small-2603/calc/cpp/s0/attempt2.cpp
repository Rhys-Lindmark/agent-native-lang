#include <iostream>
#include <string>
#include <cctype>
#include <variant>
#include <stdexcept>
#include <functional>

using namespace std;

struct ParseError {};
struct Div0Error {};

using Value = long long;

class Tokenizer {
public:
    Tokenizer(const string& line) : line(line), pos(0) {}

    char peek() {
        skipSpace();
        if (pos >= line.size()) return '\0';
        return line[pos];
    }

    char consume() {
        skipSpace();
        if (pos >= line.size()) throw ParseError{};
        return line[pos++];
    }

    string consumeWhile(function<bool(char)> pred) {
        string res;
        skipSpace();
        while (pos < line.size() && pred(line[pos])) {
            res += line[pos++];
        }
        if (res.empty()) throw ParseError{};
        return res;
    }

    void expect(char c) {
        skipSpace();
        if (pos >= line.size() || line[pos] != c) throw ParseError{};
        pos++;
    }

    Value consumeNumber() {
        skipSpace();
        size_t end;
        try {
            string numStr = consumeWhile([](char c) { return isdigit(c); });
            return stoll(numStr, &end);
        } catch (...) {
            throw ParseError{};
        }
    }

private:
    void skipSpace() {
        while (pos < line.size() && isspace(line[pos])) pos++;
    }

    const string& line;
    size_t pos;
};

Value parseExpr(Tokenizer& t);

Value parseAtom(Tokenizer& t) {
    char c = t.peek();
    if (c == '(') {
        t.consume();
        Value v = parseExpr(t);
        t.expect(')');
        return v;
    } else if (isdigit(c)) {
        return t.consumeNumber();
    } else if (c == '-') {
        t.consume();
        return -parseAtom(t);
    } else {
        throw ParseError{};
    }
}

Value parseUnary(Tokenizer& t) {
    return parseAtom(t);
}

Value parseTerm(Tokenizer& t) {
    Value left = parseUnary(t);
    while (true) {
        char op = t.peek();
        if (op == '*' || op == '/' || op == '%') {
            t.consume();
            Value right = parseUnary(t);
            switch (op) {
                case '*':
                    left *= right;
                    break;
                case '/': {
                    if (right == 0) throw Div0Error{};
                    left /= right;
                    break;
                }
                case '%': {
                    if (right == 0) throw Div0Error{};
                    left %= right;
                    break;
                }
            }
        } else {
            break;
        }
    }
    return left;
}

Value parseExpr(Tokenizer& t) {
    Value left = parseTerm(t);
    while (true) {
        char op = t.peek();
        if (op == '+' || op == '-') {
            t.consume();
            Value right = parseTerm(t);
            if (op == '+') left += right;
            else left -= right;
        } else {
            break;
        }
    }
    return left;
}

string evaluateLine(const string& line) {
    try {
        Tokenizer t(line);
        Value result = parseExpr(t);
        if (t.peek() != '\0') throw ParseError{};
        return to_string(result);
    } catch (const ParseError&) {
        return "ERR parse";
    } catch (const Div0Error&) {
        return "ERR div0";
    }
}

int main() {
    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;
        string result = evaluateLine(line);
        cout << result << '\n';
    }
    return 0;
}
