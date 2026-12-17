#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <cstdint>
#include <limits>

// A CSV parser that reads the whole stdin, then parses records.
// We'll parse incrementally from a string buffer.

struct Parser {
    const std::string &s;
    size_t pos = 0;
    bool error = false;

    Parser(const std::string &str) : s(str) {}

    bool atEnd() const { return pos >= s.size(); }

    // Parse one field. Returns false on error.
    // Handles quoted and unquoted fields.
    bool parseField(std::string &out) {
        out.clear();
        if (atEnd()) return false;
        if (s[pos] == '"') {
            // quoted field
            pos++; // skip opening quote
            while (true) {
                if (atEnd()) return false; // unterminated
                char c = s[pos];
                if (c == '"') {
                    if (pos + 1 < s.size() && s[pos+1] == '"') {
                        out.push_back('"');
                        pos += 2;
                    } else {
                        pos++; // closing quote
                        // must be followed by , \n or EOF
                        if (atEnd()) return true;
                        if (s[pos] == ',' || s[pos] == '\n') return true;
                        return false; // invalid char after closing quote
                    }
                } else {
                    out.push_back(c);
                    pos++;
                }
            }
        } else {
            // unquoted field
            while (!atEnd()) {
                char c = s[pos];
                if (c == ',') return true;
                if (c == '\n') return true;
                if (c == '"') return false; // quote in unquoted field
                out.push_back(c);
                pos++;
            }
            return true;
        }
    }

    // Parse a full record (list of fields). Returns false on error.
    // A record that is a single empty field (empty line) is signaled by
    // returning true with fields = {""} and emptyLine = true.
    bool parseRecord(std::vector<std::string> &fields, bool &emptyLine) {
        fields.clear();
        emptyLine = false;
        if (atEnd()) return false; // no more records
        // Check for empty line: if current char is '\n', it's an empty record
        if (s[pos] == '\n') {
            pos++;
            fields.push_back("");
            emptyLine = true;
            return true;
        }
        while (true) {
            std::string f;
            if (!parseField(f)) return false;
            fields.push_back(std::move(f));
            if (atEnd()) return true;
            if (s[pos] == ',') {
                pos++;
                continue;
            }
            if (s[pos] == '\n') {
                pos++;
                return true;
            }
            // Should not reach here
            return false;
        }
    }
};

// Validate integer: optional '-', then at least one digit, only digits.
bool parseInteger(const std::string &s, long long &out) {
    if (s.empty()) return false;
    size_t i = 0;
    bool neg = false;
    if (s[0] == '-') {
        neg = true;
        i = 1;
        if (i >= s.size()) return false;
    }
    long long val = 0;
    for (; i < s.size(); i++) {
        char c = s[i];
        if (c < '0' || c > '9') return false;
        int d = c - '0';
        // overflow check
        if (val > (std::numeric_limits<long long>::max() - d) / 10) return false;
        val = val * 10 + d;
    }
    out = neg ? -val : val;
    return true;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    // Read all stdin
    std::string input;
    {
        char buf[65536];
        while (std::cin.read(buf, sizeof(buf)) || std::cin.gcount() > 0) {
            input.append(buf, std::cin.gcount());
        }
    }

    // Parse first line: "G V"
    // Find first newline
    size_t nl = input.find('\n');
    std::string firstLine;
    size_t restStart;
    if (nl == std::string::npos) {
        firstLine = input;
        restStart = input.size();
    } else {
        firstLine = input.substr(0, nl);
        restStart = nl + 1;
    }

    // firstLine must be "G V" exactly: two non-empty names separated by one space
    // Names: no spaces? Task says "the names of the group column and the value column, separated by one space."
    // We'll assume names are non-empty and contain no space (since separator is one space).
    // Actually, names could contain spaces? The spec says "separated by one space" — implies exactly one space, names don't contain space.
    // We'll validate: exactly one space, both parts non-empty, no other spaces? Let's be strict: find space, split, both non-empty, and no additional space in either.
    // Actually names might contain spaces? Unlikely. Let's require: firstLine has exactly one space? Hmm.
    // The spec: "the first line is `G V`: the names of the group column and the value column, separated by one space."
    // This means format is G + " " + V. So G and V are names that don't contain space? Probably.
    // We'll split at first space, require both non-empty, and no space in either.
    size_t sp = firstLine.find(' ');
    if (sp == std::string::npos) {
        std::cout << "ERR\n";
        return 0;
    }
    std::string G = firstLine.substr(0, sp);
    std::string V = firstLine.substr(sp + 1);
    if (G.empty() || V.empty()) {
        std::cout << "ERR\n";
        return 0;
    }
    // Check no additional spaces? The spec says "separated by one space", so names shouldn't contain space.
    if (G.find(' ') != std::string::npos || V.find(' ') != std::string::npos) {
        std::cout << "ERR\n";
        return 0;
    }

    // Now parse the rest as CSV records
    std::string csv = input.substr(restStart);
    Parser parser(csv);

    std::vector<std::string> header;
    bool emptyLine;
    if (!parser.parseRecord(header, emptyLine)) {
        // No header? If csv is empty, then no header -> invalid? 
        // Task: "The first record is the header." If no records at all, is it invalid?
        // "Print nothing if there are no data records." But header is required. If no header, invalid.
        std::cout << "ERR\n";
        return 0;
    }
    if (emptyLine) {
        // Header cannot be empty line
        std::cout << "ERR\n";
        return 0;
    }

    // Header names must be distinct and must include G and V.
    // Check distinct
    {
        std::map<std::string, int> seen;
        for (auto &h : header) {
            if (seen.count(h)) {
                std::cout << "ERR\n";
                return 0;
            }
            seen[h] = 1;
        }
    }
    int gIdx = -1, vIdx = -1;
    for (size_t i = 0; i < header.size(); i++) {
        if (header[i] == G) gIdx = (int)i;
        if (header[i] == V) vIdx = (int)i;
    }
    if (gIdx == -1 || vIdx == -1) {
        std::cout << "ERR\n";
        return 0;
    }

    size_t ncols = header.size();

    // Read data records
    std::map<std::string, long long> sums;
    bool anyData = false;

    while (!parser.atEnd()) {
        std::vector<std::string> rec;
        bool el;
        if (!parser.parseRecord(rec, el)) {
            std::cout << "ERR\n";
            return 0;
        }
        if (el) {
            // empty line -> skip
            continue;
        }
        if (rec.size() != ncols) {
            std::cout << "ERR\n";
            return 0;
        }
        long long val;
        if (!parseInteger(rec[vIdx], val)) {
            std::cout << "ERR\n";
            return 0;
        }
        // Check overflow on sum? Task doesn't specify. We'll use long long and assume no overflow.
        // But to be safe, could check. Let's check and error on overflow.
        long long &s = sums[rec[gIdx]];
        // overflow check for addition
        if ((val > 0 && s > std::numeric_limits<long long>::max() - val) ||
            (val < 0 && s < std::numeric_limits<long long>::min() - val)) {
            std::cout << "ERR\n";
            return 0;
        }
        s += val;
        anyData = true;
    }

    if (!anyData) {
        // print nothing
        return 0;
    }

    // Output sorted by group value (std::map already sorted by byte order for std::string)
    for (auto &[g, s] : sums) {
        std::cout << g << '\t' << s << '\n';
    }

    return 0;
}
