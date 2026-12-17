#include <iostream>
#include <string>
#include <optional>
#include <cctype>
#include <variant>
#include <vector>

using namespace std;

// Tokenizer
enum class TokenType { Number, Plus, Minus, Mul, Div, Mod, LParen, RParen };
struct Token {
    TokenType type;
    int64_t value; // only used for Number
};

// Forward declarations
struct Expr;
struct Term;
struct Unary;
struct Atom;

using ExprPtr = variant<Expr, ParseError>;
using TermPtr = variant<Term, ParseError>;
using UnaryPtr = variant<Unary, ParseError>;
using AtomPtr = variant<Atom, ParseError>;

// Define all structs before they're used
struct ParseError {};

struct Atom {
    optional<int64_t> num;
    optional<ExprPtr> expr;
};

struct Unary {
    optional<AtomPtr> atom;
    bool neg = false;
};

struct Term {
    vector<UnaryPtr> unaries;
};

struct Expr {
    vector<TermPtr> terms;
};

int64_t evalExpr(const Expr& e);
int64_t evalTerm(const Term& t);
int64_t evalUnary(const Unary& u);
int64_t evalAtom(const Atom& a);

int64_t evalExpr(const Expr& e) {
    if (e.terms.empty()) return 0;
    int64_t res = evalTerm(get<Term>(e.terms[0]));
    for (size_t i = 1; i < e.terms.size(); ++i) {
        const auto& term = get<Term>(e.terms[i]);
        int64_t rhs = evalTerm(term);
        // Left-associative
        res += rhs;
    }
    return res;
}

int64_t evalTerm(const Term& t) {
    if (t.unaries.empty()) return 0;
    int64_t res = evalUnary(get<Unary>(t.unaries[0]));
    for (size_t i = 1; i < t.unaries.size(); ++i) {
        const auto& unary = get<Unary>(t.unaries[i]);
        int64_t rhs = evalUnary(unary);
        // Left-associative
        res *= rhs;
    }
    return res;
}

int64_t evalUnary(const Unary& u) {
    int64_t val = evalAtom(*u.atom);
    return u.neg ? -val : val;
}

int64_t evalAtom(const Atom& a) {
    if (a.num) return *a.num;
    if (a.expr) return evalExpr(*a.expr);
    return 0;
}

AtomPtr parseAtom(const vector<Token>& tokens, size_t& i) {
    if (i >= tokens.size()) return ParseError{};
    if (tokens[i].type == TokenType::Number) {
        Atom atom;
        atom.num = tokens[i].value;
        ++i;
        return atom;
    }
    if (tokens[i].type == TokenType::LParen) {
        ++i;
        ExprPtr expr = parseExpr(tokens, i);
        if (i >= tokens.size() || tokens[i].type != TokenType::RParen) return ParseError{};
        ++i;
        Atom atom;
        atom.expr = move(expr);
        return atom;
    }
    return ParseError{};
}

UnaryPtr parseUnary(const vector<Token>& tokens, size_t& i) {
    if (i < tokens.size() && tokens[i].type == TokenType::Minus) {
        ++i;
        Unary unary;
        unary.neg = true;
        unary.atom = parseUnary(tokens, i);
        return unary;
    }
    AtomPtr atom = parseAtom(tokens, i);
    if (holds_alternative<ParseError>(atom)) return ParseError{};
    Unary unary;
    unary.atom = move(atom);
    return unary;
}

TermPtr parseTerm(const vector<Token>& tokens, size_t& i) {
    Term term;
    auto unary = parseUnary(tokens, i);
    if (holds_alternative<ParseError>(unary)) return ParseError{};
    term.unaries.push_back(move(unary));
    while (i < tokens.size()) {
        TokenType op = tokens[i].type;
        if (op != TokenType::Mul && op != TokenType::Div && op != TokenType::Mod) break;
        ++i;
        unary = parseUnary(tokens, i);
        if (holds_alternative<ParseError>(unary)) return ParseError{};
        term.unaries.push_back(move(unary));
    }
    return term;
}

ExprPtr parseExpr(const vector<Token>& tokens, size_t& i) {
    Expr expr;
    auto term = parseTerm(tokens, i);
    if (holds_alternative<ParseError>(term)) return ParseError{};
    expr.terms.push_back(move(term));
    while (i < tokens.size()) {
        TokenType op = tokens[i].type;
        if (op != TokenType::Plus && op != TokenType::Minus) break;
        ++i;
        term = parseTerm(tokens, i);
        if (holds_alternative<ParseError>(term)) return ParseError{};
        expr.terms.push_back(move(term));
    }
    return expr;
}

optional<int64_t> parseAndEval(const string& line) {
    auto tokens = tokenize(line);
    if (tokens.empty()) return nullopt; // blank line ignored per task

    size_t i = 0;
    ExprPtr expr = parseExpr(tokens, i);
    if (i != tokens.size() || holds_alternative<ParseError>(expr)) {
        return nullopt;
    }

    int64_t result;
    try {
        result = evalExpr(get<Expr>(expr));
    } catch (...) {
        return nullopt;
    }
    return result;
}

vector<Token> tokenize(const string& s) {
    vector<Token> tokens;
    for (size_t i = 0; i < s.size(); ) {
        if (isspace(s[i])) {
            ++i;
            continue;
        }
        switch (s[i]) {
            case '+': tokens.push_back({TokenType::Plus, 0}); ++i; break;
            case '-': tokens.push_back({TokenType::Minus, 0}); ++i; break;
            case '*': tokens.push_back({TokenType::Mul, 0}); ++i; break;
            case '/': tokens.push_back({TokenType::Div, 0}); ++i; break;
            case '%': tokens.push_back({TokenType::Mod, 0}); ++i; break;
            case '(': tokens.push_back({TokenType::LParen, 0}); ++i; break;
            case ')': tokens.push_back({TokenType::RParen, 0}); ++i; break;
            default:
                if (isdigit(s[i])) {
                    int64_t num = 0;
                    while (i < s.size() && isdigit(s[i])) {
                        num = num * 10 + (s[i] - '0');
                        ++i;
                    }
                    tokens.push_back({TokenType::Number, num});
                } else {
                    return {};
                }
        }
    }
    return tokens;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;
        auto res = parseAndEval(line);
        if (!res) {
            cout << "ERR parse\n";
        } else {
            cout << *res << '\n';
        }
    }

    return 0;
}
