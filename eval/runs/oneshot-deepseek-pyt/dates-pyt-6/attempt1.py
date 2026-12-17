def selftest():
    # date parsing
    assert parse_date('2024-02-29') == datetime.date(2024,2,29)
    try:
        parse_date('2023-02-29')
        assert False, "should have raised"
    except ValueError:
        pass
    try:
        parse_date('2024-2-29')
        assert False
    except ValueError:
        pass
    # add days
    assert process_query('2024-02-28 + 2') == '2024-03-01'
    assert process_query('2024-03-01 + -2') == '2024-02-28'
    assert process_query('2024-03-01 + -3') == '2024-02-27'
    # difference
    assert process_query('2024-03-01 - 2023-03-01') == '366'
    assert process_query('2023-03-01 - 2024-03-01') == '-366'
    # weekday
    assert process_query('weekday 2024-01-01') == 'Monday'
    assert process_query('weekday 2024-01-07') == 'Sunday'
    # out of range
    assert process_query('9999-12-31 + 1') == 'ERR'
    assert process_query('0001-01-01 + -1') == 'ERR'
    # malformed
    assert process_query('2024-01-01 + abc') == 'ERR'
    assert process_query('2024-01-01 - 2023-01-01 extra') == 'ERR'
    assert process_query('weekday') == 'ERR'
    assert process_query('2024-01-01') == 'ERR'
    assert process_query('2024-01-01 + 1 ') == 'ERR'
    assert process_query('2024-01-01  + 1') == 'ERR'  # double space
    assert process_query('2024-01-01 + 1.5') == 'ERR'
    assert process_query('2024-01-01 - 2023-01-01') == '365'  # 2023 not leap
    # leap year edge
    assert process_query('2024-02-29 + 1') == '2024-03-01'
    assert process_query('2023-12-31 + 1') == '2024-01-01'
    assert process_query('2024-12-31 + 1') == '2025-01-01'
    # month boundaries
    assert process_query('2024-01-31 + 1') == '2024-02-01'
    assert process_query('2024-02-28 + 1') == '2024-02-29'
    assert process_query('2024-02-29 + 1') == '2024-03-01'
    # year boundaries
    assert process_query('2023-12-31 + 1') == '2024-01-01'
    assert process_query('2024-01-01 + -1') == '2023-12-31'
    # weekday edge
    assert process_query('weekday 0001-01-01') == 'Monday'  # proleptic Gregorian
    assert process_query('weekday 9999-12-31') == 'Friday'  # check
    # difference edge
    assert process_query('0001-01-01 - 0001-01-01') == '0'
    assert process_query('9999-12-31 - 0001-01-01') == '3652058'  # check
    # invalid date in difference
    assert process_query('2023-02-29 - 2023-01-01') == 'ERR'
    # invalid date in add
    assert process_query('2023-02-29 + 1') == 'ERR'
    # invalid date in weekday
    assert process_query('weekday 2023-02-29') == 'ERR'
    # extra tokens
    assert process_query('2024-01-01 + 1 + 2') == 'ERR'
    # empty line? handled in main, but process_query('') -> len 1 -> ERR
    assert process_query('') == 'ERR'
    # single token
    assert process_query('2024-01-01') == 'ERR'
    # wrong middle token
    assert process_query('2024-01-01 * 1') == 'ERR'
    # negative N with plus
    assert process_query('2024-01-01 + -1') == '2023-12-31'
    # plus sign in N
    assert process_query('2024-01-01 + +1') == '2024-01-02'
    # difference with negative? not applicable
    # large N
    assert process_query('2024-01-01 + 1000000') == 'ERR'  # out of range
