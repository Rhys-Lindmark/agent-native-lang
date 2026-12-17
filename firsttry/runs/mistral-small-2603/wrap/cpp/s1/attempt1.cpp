#include <iostream>
#include <string>
#include <vector>
#include <sstream>
#include <cctype>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string width_line;
    if (!std::getline(std::cin, width_line)) {
        std::cout << "ERR\n";
        return 0;
    }

    // Validate width
    if (width_line.empty() || width_line.size() > 3) {
        std::cout << "ERR\n";
        return 0;
    }

    for (char c : width_line) {
        if (!isdigit(c)) {
            std::cout << "ERR\n";
            return 0;
        }
    }

    int W = std::stoi(width_line);
    if (W < 1 || W > 200) {
        std::cout << "ERR\n";
        return 0;
    }

    std::vector<std::string> paragraphs;
    std::string current_paragraph;
    bool in_paragraph = false;

    std::string line;
    while (std::getline(std::cin, line)) {
        bool has_word = false;
        for (char c : line) {
            if (!isspace(c)) {
                has_word = true;
                break;
            }
        }

        if (has_word) {
            if (!in_paragraph && !current_paragraph.empty()) {
                paragraphs.push_back(current_paragraph);
                current_paragraph.clear();
            }
            in_paragraph = true;
            if (!current_paragraph.empty()) {
                current_paragraph += ' ';
            }
            current_paragraph += line;
        } else {
            if (in_paragraph) {
                paragraphs.push_back(current_paragraph);
                current_paragraph.clear();
                in_paragraph = false;
            }
        }
    }

    if (in_paragraph) {
        paragraphs.push_back(current_paragraph);
    }

    bool first_paragraph = true;
    for (const auto& paragraph : paragraphs) {
        if (!first_paragraph) {
            std::cout << '\n';
        }
        first_paragraph = false;

        std::istringstream iss(paragraph);
        std::string word;
        std::string current_line;
        bool first_word = true;

        while (iss >> word) {
            if (current_line.empty()) {
                if (word.size() > static_cast<size_t>(W)) {
                    // Handle word longer than W
                    size_t pos = 0;
                    while (pos < word.size()) {
                        size_t chunk_size = std::min(static_cast<size_t>(W), word.size() - pos);
                        if (current_line.empty()) {
                            current_line = word.substr(pos, chunk_size);
                        } else {
                            std::cout << current_line << '\n';
                            current_line = word.substr(pos, chunk_size);
                        }
                        pos += chunk_size;
                    }
                } else {
                    current_line = word;
                }
            } else {
                if (current_line.size() + 1 + word.size() <= static_cast<size_t>(W)) {
                    current_line += ' ' + word;
                } else {
                    if (word.size() > static_cast<size_t>(W)) {
                        // Handle word longer than W when current line has content
                        std::cout << current_line << '\n';
                        current_line.clear();

                        size_t pos = 0;
                        while (pos < word.size()) {
                            size_t chunk_size = std::min(static_cast<size_t>(W), word.size() - pos);
                            if (current_line.empty()) {
                                current_line = word.substr(pos, chunk_size);
                            } else {
                                std::cout << current_line << '\n';
                                current_line = word.substr(pos, chunk_size);
                            }
                            pos += chunk_size;
                        }
                    } else {
                        std::cout << current_line << '\n';
                        current_line = word;
                    }
                }
            }
        }

        if (!current_line.empty()) {
            std::cout << current_line << '\n';
        }
    }

    return 0;
}
