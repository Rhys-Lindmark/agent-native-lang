def parse_csv(text):
    records = []
    i = 0
    n = len(text)
    while i < n:
        # start of a record
        record_start = i
        fields = []
        # parse fields until newline or EOF
        while True:
            # start of a field
            field_start = i
            # check if quoted
            if i < n and text[i] == '"':
                # quoted field
                i += 1
                field_chars = []
                while True:
                    if i >= n:
                        # unclosed quote
                        raise ValueError("Unclosed quote")
                    if text[i] == '"':
                        if i+1 < n and text[i+1] == '"':
                            # escaped quote
                            field_chars.append('"')
                            i += 2
                        else:
                            # closing quote
                            i += 1
                            # next must be comma, newline, or EOF
                            if i < n and text[i] not in (',', '\n'):
                                raise ValueError("Invalid character after closing quote")
                            break
                    else:
                        field_chars.append(text[i])
                        i += 1
                field = ''.join(field_chars)
                # after closing quote, we are at comma, newline, or EOF
            else:
                # unquoted field
                field_chars = []
                while i < n and text[i] not in (',', '\n'):
                    if text[i] == '"':
                        raise ValueError("Quote in unquoted field")
                    field_chars.append(text[i])
                    i += 1
                field = ''.join(field_chars)
            fields.append(field)
            # now we are at comma, newline, or EOF
            if i < n and text[i] == ',':
                i += 1
                # continue to next field
                continue
            elif i < n and text[i] == '\n':
                i += 1
                # end of record
                break
            elif i >= n:
                # end of input
                break
            else:
                # should not happen
                raise ValueError("Unexpected character")
        # end of record
        record_end = i  # i is now after newline or at EOF
        raw_record = text[record_start:record_end]
        # check if empty line: raw_record is empty or just '\n'? Actually record_start to record_end includes the newline if present.
        # We want to skip if the record is an empty line. An empty line is when the record has no characters before the newline.
        # So we can check if raw_record is empty or raw_record == '\n'? But record_end includes the newline. So raw_record would be '\n' for an empty line.
        # But we also have the case of EOF with no characters: raw_record would be empty.
        # So we can check: if raw_record == '' or raw_record == '\n': skip.
        # But careful: a line with just ',' would be raw_record = ',\n' or ',' at EOF, not empty.
        # So we can check if raw_record.strip('\n') == ''? But that would also skip a line with just spaces? No, strip('\n') only removes newlines. So if raw_record is '\n', strip gives ''. If raw_record is '', strip gives ''. If raw_record is ' \n', strip gives ' ', not empty. So we can do: if raw_record.replace('\n', '') == '': skip. But raw_record could be '\n' or ''.
        # Actually, we can just check if raw_record in ('', '\n'): skip.
        # But wait: what if the record is just a newline? That's '\n'. What if EOF with no characters? That's ''. So condition: if raw_record == '' or raw_record == '\n': skip.
        # However, we must be careful: if the record is a single empty field due to being an empty line, we skip. But what if the record is a single empty field due to being just `""`? That would be raw_record = '""\n' or '""', which is not empty. So we don't skip.
        if raw_record == '' or raw_record == '\n':
            # skip empty line
            continue
        records.append(fields)
    return records
