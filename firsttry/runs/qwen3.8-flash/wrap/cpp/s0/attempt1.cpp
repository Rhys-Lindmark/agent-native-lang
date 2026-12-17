#include <iostream>
#include <string>
#include <vector>
#include <sstream>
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
    bool firstInPara = true;
    
    for (const std::string& word : words) {
        // Check if adding this word to the current line exceeds width
        // If currentLine is empty, we start a new line with this word (or part of it)
        
        if (currentLine.empty()) {
            // Start fresh with this word
            if ((int)word.size() <= W) {
                currentLine = word;
            } else {
                // Word longer than W: cut into pieces of exactly W
                size_t pos = 0;
                while (pos < word.size()) {
                    size_t len = std::min((size_t)W, word.size() - pos);
                    std::string piece = word.substr(pos, len);
                    
                    if (firstInPara) {
                        out << piece << "\n";
                        firstInPara = false;
                    } else {
                        // This shouldn't happen since currentLine was empty and we're starting a paragraph
                        // But logically, if we had previous content, we'd need to handle spacing.
                        // Since currentLine is empty here, we just print the piece on its own line.
                        out << piece << "\n";
                    }
                    pos += len;
                }
                // After cutting, the remainder (if any shorter than W) begins the next line.
                // The loop above handles all pieces. If the last piece was exactly W, currentLine remains empty.
                // If the last piece was less than W, it's already printed and currentLine is still empty conceptually
                // because we moved to the next iteration or finished.
                // Actually, after processing a long word, currentLine should be empty because each piece goes on its own line.
                // The problem says: "the remainder (if any, shorter than W) begins the next line"
                // So after printing all pieces, currentLine is effectively empty for the next word.
                continue;
            }
        } else {
            // currentLine is not empty
            int neededLen = currentLine.size() + 1 + word.size(); // space + word
            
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
                    // After processing long word, currentLine is empty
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
    // Also check length constraints implicitly by value range
    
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
    
    // Read rest of input
    std::vector<std::string> paragraphs;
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
                paragraphs.push_back(""); // marker? No, let's store vectors directly
                // Actually, let's change approach: collect paragraphs as vector<vector<string>>
            }
        } else {
            // Add words to current paragraph
            for (const auto& w : words) {
                currentParaWords.push_back(w);
            }
        }
        
        // Handle paragraph boundaries
        if (words.empty()) {
            if (!currentParaWords.empty()) {
                paragraphs.emplace_back(); // placeholder, will fix below
                // Let me restructure: use a vector of vector of strings
            }
        }
    }
    
    // Redo the reading logic more cleanly
    // Reset and re-read isn't possible easily. Let me rewrite the main reading section.
    
    // I'll restart the reading part properly.
    
    // Clear everything and redo
    // Since I can't easily undo, let me refactor the entire main function logic.
    
    // Actually, let me just rewrite the whole program correctly.
    
    return 0;
}
