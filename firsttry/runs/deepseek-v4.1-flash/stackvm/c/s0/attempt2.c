char *colon = strchr(s, ':');
if (colon && colon[1] == '\0') {
    *colon = '\0';
    int ok = 1;
    char *p = s;
    if (!is_ident_start((unsigned char)*p)) ok = 0;
    else {
        p++;
        while (*p) {
            if (!is_ident_char((unsigned char)*p)) { ok = 0; break; }
            p++;
        }
    }
    if (ok) {
        add_label(s, prog_len);
        continue;
    }
    *colon = ':';
}
