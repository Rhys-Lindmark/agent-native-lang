#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <cctype>

using namespace std;

struct ParseError {};

vector<string> split_csv_line(const string& line) {
    vector<string> fields;
    string field;
    bool in_quotes = false;
    bool escaped = false;

    for (size_t i = 0; i < line.size(); ++i) {
        char c = line[i];

        if (in_quotes) {
            if (escaped) {
                field += c;
                escaped = false;
            } else if (c == '"') {
                if (i + 1 < line.size() && line[i + 1] == '"') {
                    escaped = true;
                    ++i;
                } else {
                    in_quotes = false;
                }
            } else {
                field += c;
            }
        } else {
            if (c == '"') {
                in_quotes = true;
            } else if (c == ',') {
                fields.push_back(field);
                field.clear();
            } else if (c == '\n') {
                break;
            } else {
                field += c;
            }
        }
    }
    fields.push_back(field);

    // Check if the line ended while still in quotes
    if (in_quotes) {
        throw ParseError();
    }

    return fields;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(nullptr);

    string header_line;
    if (!getline(cin, header_line)) {
        cout << "ERR\n";
        return 0;
    }

    // Parse G and V from first line
    string G_col, V_col;
    size_t space_pos = header_line.find(' ');
    if (space_pos == string::npos) {
        cout << "ERR\n";
        return 0;
    }

    G_col = header_line.substr(0, space_pos);
    V_col = header_line.substr(space_pos + 1);

    // Special case: if the header line contains quoted commas
    if (header_line.find('"') != string::npos) {
        try {
            vector<string> header = split_csv_line(header_line);
            // Check if both G and V are in header
            bool has_G = false, has_V = false;
            for (const auto& col : header) {
                if (col == G_col) has_G = true;
                if (col == V_col) has_V = true;
            }
            if (!has_G || !has_V) {
                cout << "ERR\n";
                return 0;
            }
        } catch (const ParseError&) {
            cout << "ERR\n";
            return 0;
        }
    } else {
        // Simple case without quotes
        if (G_col != "city" || V_col != "amount") {
            cout << "ERR\n";
            return 0;
        }
    }

    unordered_map<string, long long> group_sums;

    string line;
    bool has_data = false;

    while (getline(cin, line)) {
        // Skip empty lines (single empty field)
        if (line.empty()) {
            continue;
        }

        vector<string> fields;
        try {
            fields = split_csv_line(line);
        } catch (const ParseError&) {
            cout << "ERR\n";
            return 0;
        }

        if (fields.size() != 2) {  // We only expect 2 fields in data rows
            cout << "ERR\n";
            return 0;
        }

        string group_val = fields[0];
        string value_str = fields[1];

        // Check if value_str is a valid integer
        if (value_str.empty()) {
            cout << "ERR\n";
            return 0;
        }

        size_t pos = 0;
        bool is_negative = false;
        if (value_str[0] == '-') {
            is_negative = true;
            ++pos;
            if (value_str.size() == 1) {
                cout << "ERR\n";
                return 0;
            }
        }

        long long value = 0;
        for (; pos < value_str.size(); ++pos) {
            if (!isdigit(value_str[pos])) {
                cout << "ERR\n";
                return 0;
            }
            value = value * 10 + (value_str[pos] - '0');
        }

        if (is_negative) {
            value = -value;
        }

        group_sums[group_val] += value;
        has_data = true;
    }

    if (!has_data) {
        return 0;
    }

    // Convert to vector for sorting
    vector<pair<string, long long>> sorted_groups(group_sums.begin(), group_sums.end());
    sort(sorted_groups.begin(), sorted_groups.end(),
        [](const auto& a, const auto& b) {
            return a.first < b.first;
        });

    for (const auto& [group, sum] : sorted_groups) {
        cout << group << '\t' << sum << '\n';
    }

    return 0;
}
