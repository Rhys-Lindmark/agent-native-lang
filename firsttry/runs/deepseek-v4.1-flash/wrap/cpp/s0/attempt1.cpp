#include <iostream>
#include <string>
#include <vector>
#include <sstream>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string firstLine;
    if (!std::getline(std::cin, firstLine)) {
        std::cout << "ERR\n";
        return 0;
    }

    // Validate W: decimal integer 1..200, no sign, no leading zero, no extra chars
    bool valid = !firstLine.empty();
    if (valid) {
        for (char c : firstLine) {
            if (c < '0' || c > '9') { valid = false; break; }
        }
    }
    if (valid && firstLine.size() > 1 && firstLine[0] == '0') valid = false;

    long long W = 0;
    if (valid) {
        for (char c : firstLine) {
            W = W * 10 + (c - '0');
            if (W > 200) { valid = false; break; }
        }
        if (valid && W < 1) valid = false;
    }

    if (!valid) {
        std::cout << "ERR\n";
        return 0;
    }

    int width = (int)W;

    // Read rest of input
    std::string rest;
    {
        std::ostringstream ss;
        ss << std::cin.rdbuf();
        rest = ss.str();
    }

    // Split into paragraphs: lines with at least one word
    // We'll process line by line, collecting words per paragraph.
    std::vector<std::vector<std::string>> paragraphs;
    std::vector<std::string> currentWords;

    auto flushParagraph = [&]() {
        if (!currentWords.empty()) {
            paragraphs.push_back(std::move(currentWords));
            currentWords.clear();
        }
    };

    // Tokenize rest by lines, then words
    size_t pos = 0;
    while (pos <= rest.size()) {
        size_t nl = rest.find('\n', pos);
        std::string line;
        if (nl == std::string::npos) {
            line = rest.substr(pos);
            pos = rest.size() + 1;
        } else {
            line = rest.substr(pos, nl - pos);
            pos = nl + 1;
        }

        // Extract words from this line
        std::vector<std::string> lineWords;
        size_t i = 0;
        while (i < line.size()) {
            while (i < line.size() && (line[i] == ' ' || line[i] == '\n')) i++;
            if (i >= line.size()) break;
            size_t start = i;
            while (i < line.size() && line[i] != ' ' && line[i] != '\n') i++;
            lineWords.push_back(line.substr(start, i - start));
        }

        if (lineWords.empty()) {
            flushParagraph();
        } else {
            for (auto &w : lineWords) currentWords.push_back(std::move(w));
        }
    }
    flushParagraph();

    if (paragraphs.empty()) {
        return 0;
    }

    // Wrap each paragraph
    std::vector<std::string> output;
    for (size_t p = 0; p < paragraphs.size(); p++) {
        if (p > 0) output.push_back(""); // blank line between paragraphs

        const auto &words = paragraphs[p];
        std::string curLine;
        bool haveLine = false;

        auto emitLine = [&]() {
            output.push_back(curLine);
            curLine.clear();
            haveLine = false;
        };

        for (const auto &word : words) {
            if ((int)word.size() <= width) {
                if (!haveLine) {
                    curLine = word;
                    haveLine = true;
                } else {
                    if ((int)(curLine.size() + 1 + word.size()) <= width) {
                        curLine += ' ';
                        curLine += word;
                    } else {
                        emitLine();
                        curLine = word;
                        haveLine = true;
                    }
                }
            } else {
                // Long word: if current line non-empty, emit it
                if (haveLine) emitLine();
                // Cut into pieces of exactly W
                size_t idx = 0;
                while (word.size() - idx >= (size_t)width) {
                    output.push_back(word.substr(idx, width));
                    idx += width;
                }
                if (idx < word.size()) {
                    curLine = word.substr(idx);
                    haveLine = true;
                }
            }
        }
        if (haveLine) emitLine();
    }

    for (auto &l : output) {
        std::cout << l << '\n';
    }

    return 0;
}
