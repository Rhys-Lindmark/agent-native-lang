#include <iostream>
#include <string>
#include <vector>
#include <cctype>

bool isWordChar(char c) {
    return c != ' ' && c != '\n' && c != '\r';
}

std::vector<std::string> extractWords(const std::string& line) {
    std::vector<std::string> words;
    std::string current;
    for (char c : line) {
        if (isWordChar(c)) {
            current += c;
        } else {
            if (!current.empty()) {
                words.push_back(current);
                current.clear();
            }
        }
    }
    if (!current.empty()) {
        words.push_back(current);
    }
    return words;
}

void wrapParagraph(const std::vector<std::string>& words, int W, std::ostream& out) {
    if (words.empty()) return;
    
    std::string currentLine;
    
    for (const std::string& word : words) {
        if (currentLine.empty()) {
            // Start a new line with this word
            if ((int)word.size() <= W) {
                currentLine = word;
            } else {
                // Word longer than W: cut into pieces of exactly W
                size_t pos = 0;
                while (pos < word.size()) {
                    size_t len = std::min((size_t)W, word.size() - pos);
                    std::string piece = word.substr(pos, len);
                    out << piece << "\n";
                    pos += len;
                }
                // After processing a long word, currentLine remains empty because
                // each piece was printed on its own line. The next word will start fresh.
                continue;
            }
        } else {
            // Check if we can add the word to the current line
            int neededLen = static_cast<int>(currentLine.size()) + 1 + static_cast<int>(word.size());
            
            if (neededLen <= W) {
                currentLine += " " + word;
            } else {
                // Print current line and start new one
                out << currentLine << "\n";
                currentLine.clear();
                
                // Now place the word on the new line
                if ((int)word.size() <= W) {
                    currentLine = word;
                } else {
                    // Word longer than W: cut into pieces of exactly W
                    size_t pos = 0;
                    while (pos < word.size()) {
                        size_t len = std::min((size_t)W, word.size() - pos);
                        std::string piece = word.substr(pos, len);
                        out << piece << "\n";
                        pos += len;
                    }
                    continue;
                }
            }
        }
    }
    
    // Don't forget the last line in the paragraph
    if (!currentLine.empty()) {
        out << currentLine << "\n";
    }
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    
    std::string firstLine;
    if (!std::getline(std::cin, firstLine)) {
        std::cout << "ERR\n";
        return 0;
    }
    
    // Remove potential \r from Windows line endings
    if (!firstLine.empty() && firstLine.back() == '\r') {
        firstLine.pop_back();
    }
    
    // Validate width W
    if (firstLine.empty()) {
        std::cout << "ERR\n";
        return 0;
    }
    
    // Check that firstLine contains only digits, no sign, no leading zero unless it's "0" (but W >= 1 so "0" is invalid)
    for (char c : firstLine) {
        if (!std::isdigit(static_cast<unsigned char>(c))) {
            std::cout << "ERR\n";
            return 0;
        }
    }
    
    // No leading zero unless the number is "0", but W must be 1-200, so "0" is invalid anyway
    if (firstLine[0] == '0') {
        std::cout << "ERR\n";
        return 0;
    }
    
    int W = 0;
    try {
        // Use stoll to avoid overflow issues during parsing, then check range
        long long val = std::stoll(firstLine);
        if (val < 1 || val > 200) {
            std::cout << "ERR\n";
            return 0;
        }
        W = static_cast<int>(val);
    } catch (...) {
        std::cout << "ERR\n";
        return 0;
    }
    
    // Read rest of input and collect paragraphs
    std::vector<std::vector<std::string>> paragraphs;
    std::vector<std::string> currentParaWords;
    std::string line;
    
    while (std::getline(std::cin, line)) {
        // Remove \r if present
        if (!line.empty() && line.back() == '\r') {
            line.pop_back();
        }
        
        std::vector<std::string> words = extractWords(line);
        
        if (words.empty()) {
            // Empty line or only spaces: separates paragraphs
            if (!currentParaWords.empty()) {
                paragraphs.push_back(currentParaWords);
                currentParaWords.clear();
            }
        } else {
            // Add words to current paragraph
            for (const auto& w : words) {
                currentParaWords.push_back(w);
            }
        }
    }
    
    // Don't forget the last paragraph if there are remaining words
    if (!currentParaWords.empty()) {
        paragraphs.push_back(currentParaWords);
    }
    
    // Output wrapped paragraphs with exactly one empty line between consecutive paragraphs
    for (size_t i = 0; i < paragraphs.size(); ++i) {
        if (i > 0) {
            std::cout << "\n";
        }
        wrapParagraph(paragraphs[i], W, std::cout);
    }
    
    return 0;
}
