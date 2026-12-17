#include <iostream>
#include <string>
#include <vector>
#include <cctype>

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(nullptr);

    // Read first line for width W
    std::string firstLine;
    if (!std::getline(std::cin, firstLine)) {
        std::cout << "ERR\n";
        return 0;
    }

    // Validate first line: must be a decimal integer from 1 to 200 with no sign and no leading zero
    int W = -1;
    bool valid = true;
    
    if (firstLine.empty()) {
        valid = false;
    } else {
        // Check each character is a digit
        for (char c : firstLine) {
            if (!std::isdigit(static_cast<unsigned char>(c))) {
                valid = false;
                break;
            }
        }
        
        if (valid) {
            // No leading zero unless the number itself is just "0" but that's invalid since range is 1-200
            if (firstLine[0] == '0') {
                valid = false;
            } else {
                // Parse the integer
                try {
                    long long val = std::stoll(firstLine);
                    if (val < 1 || val > 200) {
                        valid = false;
                    } else {
                        W = static_cast<int>(val);
                    }
                } catch (...) {
                    valid = false;
                }
            }
        }
    }

    if (!valid) {
        std::cout << "ERR\n";
        return 0;
    }

    // Read all remaining lines
    std::vector<std::string> lines;
    std::string line;
    while (std::getline(std::cin, line)) {
        lines.push_back(line);
    }

    // Split into paragraphs
    // A paragraph is a run of lines that contain at least one word
    // Paragraphs are separated by one or more lines with no words (empty or only spaces)
    
    struct Word {
        std::string text;
    };
    
    std::vector<std::vector<Word>> paragraphs;
    std::vector<Word> currentParagraph;
    bool inParagraph = false;

    for (const auto& l : lines) {
        // Extract words from this line
        std::vector<Word> wordsInLine;
        size_t i = 0;
        size_t len = l.size();
        
        while (i < len) {
            // Skip spaces
            while (i < len && l[i] == ' ') {
                ++i;
            }
            if (i >= len) break;
            
            // Collect word (maximal run of chars other than space and newline)
            size_t start = i;
            while (i < len && l[i] != ' ') {
                ++i;
            }
            std::string w = l.substr(start, i - start);
            wordsInLine.push_back({w});
        }

        if (wordsInLine.empty()) {
            // This line has no words
            if (inParagraph) {
                // End current paragraph
                paragraphs.push_back(currentParagraph);
                currentParagraph.clear();
                inParagraph = false;
            }
        } else {
            // This line has at least one word
            if (!inParagraph) {
                inParagraph = true;
                currentParagraph.clear();
            }
            for (auto& w : wordsInLine) {
                currentParagraph.push_back(w);
            }
        }
    }

    // Don't forget the last paragraph if we were in one
    if (inParagraph && !currentParagraph.empty()) {
        paragraphs.push_back(currentParagraph);
    }

    // If no words at all, print nothing
    if (paragraphs.empty()) {
        return 0;
    }

    // Wrap each paragraph greedily
    std::vector<std::string> outputLines;
    
    for (size_t pIdx = 0; pIdx < paragraphs.size(); ++pIdx) {
        const auto& para = paragraphs[pIdx];
        
        std::string currentLine;
        
        for (const auto& word : para) {
            const std::string& w = word.text;
            
            if (static_cast<int>(w.size()) > W) {
                // Word longer than W
                
                // If current line is not empty, flush it first
                if (!currentLine.empty()) {
                    outputLines.push_back(currentLine);
                    currentLine.clear();
                }
                
                // Cut the word into pieces of exactly W characters
                size_t pos = 0;
                while (pos < w.size()) {
                    size_t remaining = w.size() - pos;
                    if (remaining >= static_cast<size_t>(W)) {
                        std::string piece = w.substr(pos, W);
                        outputLines.push_back(piece);
                        pos += W;
                    } else {
                        // Remainder shorter than W, starts a new line
                        currentLine = w.substr(pos, remaining);
                        pos += remaining;
                    }
                }
            } else {
                // Normal word
                if (currentLine.empty()) {
                    // Start new line with this word
                    currentLine = w;
                } else {
                    // Try to add with a single space
                    if (static_cast<int>(currentLine.size() + 1 + w.size()) <= W) {
                        currentLine += " ";
                        currentLine += w;
                    } else {
                        // Doesn't fit, flush current line and start new
                        outputLines.push_back(currentLine);
                        currentLine = w;
                    }
                }
            }
        }
        
        // Flush any remaining current line
        if (!currentLine.empty()) {
            outputLines.push_back(currentLine);
        }
        
        // Add empty line between consecutive paragraphs (but not after the last one)
        if (pIdx < paragraphs.size() - 1) {
            outputLines.push_back("");
        }
    }

    // Print all output lines
    for (const auto& ol : outputLines) {
        std::cout << ol << "\n";
    }

    return 0;
}
