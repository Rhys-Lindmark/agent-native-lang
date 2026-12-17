#include <iostream>
#include <string>
#include <vector>
#include <map>

using namespace std;

bool is_integer(const string& s) {
    if (s.empty()) return false;
    size_t start = 0;
    if (s[0] == '-') {
        start = 1;
        if (s.size() == 1) return false;
    }
    for (size_t i = start; i < s.size(); ++i) {
        if (!isdigit((unsigned char)s[i])) return false;
    }
    return true;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    string g_name, v_name;
    if (!(cin >> g_name >> v_name)) return 0;
    string dummy;
    getline(cin, dummy);

    vector<string> header;
    bool header_found = false;
    
    auto get_row = [&](vector<string>& row) -> int {
        row.clear();
        string field;
        bool in_quotes = false;
        bool field_started = false;
        bool line_has_content = false;
        while (true) {
            int c = cin.get();
            if (c == EOF) {
                if (in_quotes) return -1; // ERR
                if (!line_has_content) return 0; // EOF
                row.push_back(field);
                return 1; // Success
            }
            line_has_content = true;
            if (!in_quotes) {
                if (c == '"') {
                    if (field_started) return -1;
                    in_quotes = true;
                    field_started = true;
                } else if (c == ',') {
                    row.push_back(field);
                    field.clear();
                    field_started = false;
                } else if (c == '\n') {
                    row.push_back(field);
                    return 1;
                } else {
                    field += (char)c;
                    field_started = true;
                }
            } else {
                if (c == '"') {
                    if (cin.peek() == '"') {
                        cin.get();
                        field += '"';
                    } else {
                        in_quotes = false;
                    }
                } else {
                    field += (char)c;
                }
            }
        }
    };

    int res = get_row(header);
    if (res <= 0) {
        if (res == -1) cout << "ERR" << endl;
        return 0;
    }

    int g_idx = -1, v_idx = -1;
    for (int i = 0; i < (int)header.size(); ++i) {
        if (header[i] == g_name) {
            if (g_idx != -1) { cout << "ERR" << endl; return 0; }
            g_idx = i;
        }
        if (header[i] == v_name) {
            if (v_idx != -1) { cout << "ERR" << endl; return 0; }
            v_idx = i;
        }
    }
    if (g_idx == -1 || v_idx == -1) { cout << "ERR" << endl; return 0; }

    map<string, long long> totals;
    bool has_data = false;
    vector<string> row;
    while ((res = get_row(row)) != 0) {
        if (res == -1) { cout << "ERR" << endl; return 0; }
        if (row.size() == 1 && row[0].empty()) continue;
        if (row.size() != header.size()) { cout << "ERR" << endl; return 0; }
        if (!is_integer(row[v_idx])) { cout << "ERR" << endl; return 0; }
        totals[row[g_idx]] += stoll(row[v_idx]);
        has_data = true;
    }

    if (has_data) {
        for (auto const& [group, sum] : totals) {
            cout << group << "\t" << sum << "\n";
        }
    }

    return 0;
}
