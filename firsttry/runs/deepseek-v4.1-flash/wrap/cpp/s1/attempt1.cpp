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

    // Validate width: decimal integer 1..200, no sign, no leading zero
    bool valid = true;
    if (firstLine.empty()) valid = false;
    else {
        for (char c : firstLine) {
            if (c < '0' || c > '9') { valid = false; break; }
        }
        if (valid) {
            if (firstLine.size() > 1 && firstLine[0] == '0') valid = false;
            if (valid) {
                if (firstLine.size() > 3) valid = false;
                else {
                    int w = std::stoi(firstLine);
                    if (w < 1 || w > 200) valid = false;
                }
            }
        }
    }

    if (!valid) {
        std::cout << "ERR\n";
        return 0;
    }

    int W = std::stoi(firstLine);

    // Read rest of input
    std::string rest;
    {
        std::ostringstream oss;
        oss << std::cin.rdbuf();
        rest = oss.str();
    }

    // Parse into paragraphs: split by lines, group consecutive lines with words
    // A line has words if it contains at least one non-space, non-newline char
    std::vector<std::vector<std::string>> paragraphs;
    std::vector<std::string> currentWords;
    bool inParagraph = false;

    size_t i = 0, n = rest.size();
    while (i < n) {
        // Read one line
        size_t j = i;
        while (j < n && rest[j] != '\n') j++;
        std::string line = rest.substr(i, j - i);
        i = (j < n) ? j + 1 : j;

        // Check if line has any word (non-space char)
        bool hasWord = false;
        for (char c : line) {
            if (c != ' ') { hasWord = true; break; }
        }

        if (hasWord) {
            inParagraph = true;
            // Extract words from line
            size_t k = 0, len = line.size();
            while (k < len) {
                while (k < len && line[k] == ' ') k++;
                if (k >= len) break;
                size_t start = k;
                while (k < len && line[k] != ' ') k++;
                currentWords.push_back(line.substr(start, k - start));
            }
        } else {
            if (inParagraph) {
                paragraphs.push_back(std::move(currentWords));
                currentWords.clear();
                inParagraph = false;
            }
        }
    }
    if (inParagraph) {
        paragraphs.push_back(std::move(currentWords));
    }

    if (paragraphs.empty()) {
        return 0;
    }

    // Wrap each paragraph
    std::vector<std::string> outputLines;
    for (size_t p = 0; p < paragraphs.size(); p++) {
        if (p > 0) outputLines.push_back(""); // empty line between paragraphs

        std::string curLine;
        bool lineHasContent = false;

        auto flushLine = [&]() {
            if (lineHasContent) {
                outputLines.push_back(curLine);
                curLine.clear();
                lineHasContent = false;
            }
        };

        for (const std::string& word : paragraphs[p]) {
            if ((int)word.size() <= W) {
                if (!lineHasContent) {
                    curLine = word;
                    lineHasContent = true;
                } else {
                    if ((int)(curLine.size() + 1 + word.size()) <= W) {
                        curLine += ' ';
                        curLine += word;
                    } else {
                        flushLine();
                        curLine = word;
                        lineHasContent = true;
                    }
                }
            } else {
                // Word longer than W
                if (lineHasContent) {
                    flushLine();
                }
                // Cut into pieces of exactly W
                size_t pos = 0;
                while (word.size() - pos >= (size_t)W) {
                    outputLines.push_back(word.substr(pos, W));
                    pos += W;
                }
                size_t rem = word.size() - pos;
                if (rem > 0) {
                    curLine = word.substr(pos, rem);
                    lineHasContent = true;
                } else {
                    curLine.clear();
                    lineHasContent = false;
                }
            }
        }
        flushLine();
    }

    for (const auto& l : outputLines) {
        std::cout << l << '\n';
    }

    return 0;
}
