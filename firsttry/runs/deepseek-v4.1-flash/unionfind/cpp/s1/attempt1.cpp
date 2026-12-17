#include <cstdio>
#include <cstdint>
#include <vector>
#include <string>
#include <iostream>

struct DSU {
    std::vector<int> parent;
    std::vector<int> sz;
    int groups;

    DSU(int n) : parent(n + 1), sz(n + 1, 1), groups(n) {
        for (int i = 1; i <= n; ++i) parent[i] = i;
    }

    int find(int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];
            x = parent[x];
        }
        return x;
    }

    void unite(int a, int b) {
        int ra = find(a), rb = find(b);
        if (ra == rb) return;
        if (sz[ra] < sz[rb]) std::swap(ra, rb);
        parent[rb] = ra;
        sz[ra] += sz[rb];
        --groups;
    }

    bool same(int a, int b) {
        return find(a) == find(b);
    }

    int size(int a) {
        return sz[find(a)];
    }
};

static bool parse_int(const std::string& s, int64_t& out) {
    if (s.empty()) return false;
    size_t i = 0;
    bool neg = false;
    if (s[0] == '-') { neg = true; i = 1; if (s.size() == 1) return false; }
    else if (s[0] == '+') { i = 1; if (s.size() == 1) return false; }
    int64_t val = 0;
    for (; i < s.size(); ++i) {
        char c = s[i];
        if (c < '0' || c > '9') return false;
        int d = c - '0';
        // overflow check for int64
        if (val > (INT64_MAX - d) / 10) return false;
        val = val * 10 + d;
    }
    out = neg ? -val : val;
    return true;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string line;
    // Read N
    int N = 0;
    {
        if (!std::getline(std::cin, line)) return 0;
        // parse first line as N
        // trim possible \r
        while (!line.empty() && (line.back() == '\r' || line.back() == '\n' || line.back() == ' ')) line.pop_back();
        int64_t v;
        if (!parse_int(line, v) || v < 1 || v > 200000) {
            // N invalid; but spec says valid. Still exit 0.
            return 0;
        }
        N = (int)v;
    }

    DSU dsu(N);
    std::string out;
    out.reserve(1 << 20);

    while (std::getline(std::cin, line)) {
        // trim trailing \r
        while (!line.empty() && (line.back() == '\r' || line.back() == '\n')) line.pop_back();
        if (line.empty()) continue;

        // Tokenize by single spaces
        // Commands: U a b | Q a b | S a | C
        size_t pos = 0;
        size_t len = line.size();
        // Get first token
        size_t sp = line.find(' ', pos);
        std::string cmd;
        if (sp == std::string::npos) {
            cmd = line;
            pos = len;
        } else {
            cmd = line.substr(0, sp);
            pos = sp + 1;
        }

        if (cmd == "C") {
            // must have no extra tokens? Spec says command C. If extra tokens, still treat as C? We'll just handle C.
            out += std::to_string(dsu.groups);
            out += '\n';
            continue;
        }

        if (cmd == "S") {
            // one operand
            if (pos >= len) {
                out += "ERR\n";
                continue;
            }
            size_t sp2 = line.find(' ', pos);
            std::string tok;
            if (sp2 == std::string::npos) {
                tok = line.substr(pos);
                pos = len;
            } else {
                tok = line.substr(pos, sp2 - pos);
                pos = sp2 + 1;
            }
            int64_t a;
            if (!parse_int(tok, a) || a < 1 || a > N) {
                out += "ERR\n";
                continue;
            }
            out += std::to_string(dsu.size((int)a));
            out += '\n';
            continue;
        }

        if (cmd == "U" || cmd == "Q") {
            // two operands
            if (pos >= len) {
                out += "ERR\n";
                continue;
            }
            size_t sp2 = line.find(' ', pos);
            std::string tok1, tok2;
            if (sp2 == std::string::npos) {
                tok1 = line.substr(pos);
                pos = len;
                // missing second operand
                out += "ERR\n";
                continue;
            } else {
                tok1 = line.substr(pos, sp2 - pos);
                pos = sp2 + 1;
            }
            if (pos >= len) {
                out += "ERR\n";
                continue;
            }
            size_t sp3 = line.find(' ', pos);
            if (sp3 == std::string::npos) {
                tok2 = line.substr(pos);
                pos = len;
            } else {
                tok2 = line.substr(pos, sp3 - pos);
                pos = sp3 + 1;
            }
            int64_t a, b;
            bool ok1 = parse_int(tok1, a);
            bool ok2 = parse_int(tok2, b);
            if (!ok1 || !ok2 || a < 1 || a > N || b < 1 || b > N) {
                out += "ERR\n";
                continue;
            }
            if (cmd == "U") {
                dsu.unite((int)a, (int)b);
            } else {
                out += dsu.same((int)a, (int)b) ? "YES\n" : "NO\n";
            }
            continue;
        }

        // Unknown command
        out += "ERR\n";
    }

    std::cout << out;
    return 0;
}
