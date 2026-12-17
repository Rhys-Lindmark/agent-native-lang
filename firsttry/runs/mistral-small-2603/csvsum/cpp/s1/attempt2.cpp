#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <unordered_map>
#include <cctype>
#include <algorithm>
#include <limits>

struct CSVParser {
    std::istream& in;
    char separator = ',';
    char quote_char = '"';
    bool in_quote = false;
    std::string buffer;
    std::vector<std::string> header;
    int line_number = 0;

    CSVParser(std::istream& in) : in(in) {}

    bool parse_header() {
        if (!std::getline(in, buffer)) {
            return false;
        }
        line_number = 1;
        if (buffer.empty()) {
            return false;
        }
        return true;
    }

    bool read_header() {
        if (!parse_header()) {
            return false;
        }
        header = split_csv_line(buffer);
        if (header.size() < 2) return false;
        return true;
    }

    std::vector<std::string> split_csv_line(std::string line) {
        std::vector<std::string> fields;
        std::string field;
        bool in_quote = false;
        for (size_t i = 0; i < line.size(); ++i) {
            char c = line[i];
            if (in_quote) {
                if (c == quote_char) {
                    if (i + 1 < line.size() && line[i + 1] == quote_char) {
                        field += quote_char;
                        i++;
                    } else {
                        in_quote = false;
                    }
                } else {
                    field += c;
                }
            } else {
                if (c == quote_char) {
                    in_quote = true;
                } else if (c == separator) {
                    fields.push_back(field);
                    field.clear();
                } else {
                    field += c;
                }
            }
        }
        fields.push_back(field);
        return fields;
    }

    std::vector<std::string> read_record() {
        if (!std::getline(in, buffer)) {
            return {};
        }
        line_number++;
        if (buffer.empty()) {
            return {};
        }
        return split_csv_line(buffer);
    }

    bool validate_header(const std::vector<std::string>& header, const std::string& group_col, const std::string& value_col) {
        if (header.size() < 2) return false;
        for (size_t i = 0; i < header.size(); ++i) {
            for (size_t j = i + 1; j < header.size(); ++j) {
                if (header[i] == header[j]) {
                    return false;
                }
            }
        }
        bool found_group = false;
        bool found_value = false;
        for (const auto& h : header) {
            if (h == group_col) found_group = true;
            if (h == value_col) found_value = true;
        }
        return found_group && found_value;
    }
};

int main() {
    CSVParser parser(std::cin);
    if (!parser.read_header()) {
        std::cout << "ERR\n";
        return 0;
    }

    std::string group_col, value_col;
    std::cin >> group_col >> value_col;
    std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');

    if (!parser.validate_header(parser.header, group_col, value_col)) {
        std::cout << "ERR\n";
        return 0;
    }

    int group_col_idx = -1, value_col_idx = -1;
    for (size_t i = 0; i < parser.header.size(); ++i) {
        if (parser.header[i] == group_col) group_col_idx = i;
        if (parser.header[i] == value_col) value_col_idx = i;
    }

    std::map<std::string, long long> group_sums;

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        auto record = parser.split_csv_line(line);
        if (record.size() != parser.header.size()) {
            std::cout << "ERR\n";
            return 0;
        }
        const std::string& group_val = record[group_col_idx];
        const std::string& value_str = record[value_col_idx];
        if (value_str.empty()) {
            std::cout << "ERR\n";
            return 0;
        }
        bool negative = false;
        size_t start = 0;
        if (value_str[0] == '-') {
            negative = true;
            start = 1;
        }
        if (start >= value_str.size()) {
            std::cout << "ERR\n";
            return 0;
        }
        for (size_t i = start; i < value_str.size(); ++i) {
            if (!isdigit(value_str[i])) {
                std::cout << "ERR\n";
                return 0;
            }
        }
        long long value = std::stoll(value_str);
        group_sums[group_val] += value;
    }

    for (const auto& [group, sum] : group_sums) {
        std::cout << group << '\t' << sum << '\n';
    }

    return 0;
}
