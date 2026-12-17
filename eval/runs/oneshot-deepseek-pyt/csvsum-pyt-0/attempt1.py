import sys

def parse_csv(text):
    # returns list of records (list of list of strings), skipping empty lines
    # raises ValueError on invalid
    records = []
    current_record = []
    current_field = []
    in_quotes = False
    after_closing_quote = False
    field_started = False
    record_started = False
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if in_quotes:
            if c == '"':
                # check next char
                if i+1 < n and text[i+1] == '"':
                    current_field.append('"')
                    i += 2
                    continue
                else:
                    in_quotes = False
                    after_closing_quote = True
                    i += 1
                    continue
            else:
                current_field.append(c)
                i += 1
                continue
        if after_closing_quote:
            if c == ',':
                # finish field
                current_record.append(''.join(current_field))
                current_field = []
                field_started = False
                after_closing_quote = False
                i += 1
                continue
            elif c == '\n':
                # finish field and record
                current_record.append(''.join(current_field))
                current_field = []
                field_started = False
                after_closing_quote = False
                # finish record
                records.append(current_record)
                current_record = []
                record_started = False
                i += 1
                continue
            else:
                raise ValueError("Invalid character after closing quote")
        # not in quotes, not after closing quote
        if c == '"':
            if field_started:
                raise ValueError("Quote in unquoted field")
            # start quoted field
            in_quotes = True
            field_started = True
            record_started = True
            i += 1
            continue
        if c == ',':
            # finish field (unquoted)
            current_record.append(''.join(current_field))
            current_field = []
            field_started = False
            record_started = True
            i += 1
            continue
        if c == '\n':
            if not record_started:
                # empty line, skip
                i += 1
                continue
            # finish field and record
            current_record.append(''.join(current_field))
            current_field = []
            field_started = False
            records.append(current_record)
            current_record = []
            record_started = False
            i += 1
            continue
        # regular character
        current_field.append(c)
        field_started = True
        record_started = True
        i += 1
    # end of input
    if in_quotes:
        raise ValueError("Unclosed quote")
    if after_closing_quote:
        # finish field and record
        current_record.append(''.join(current_field))
        current_field = []
        field_started = False
        after_closing_quote = False
        records.append(current_record)
        current_record = []
        record_started = False
    elif field_started or record_started:
        # finish field and record
        current_record.append(''.join(current_field))
        current_field = []
        field_started = False
        records.append(current_record)
        current_record = []
        record_started = False
    # if nothing started, no record
    return records
