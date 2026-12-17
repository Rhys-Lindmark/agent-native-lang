sub parse_csv {
    my ($text) = @_;
    my @records;
    my $len = length($text);
    my $pos = 0;

    while ($pos < $len) {
        my @fields;
        my $record_done = 0;

        while (1) {
            my $field = '';
            if ($pos < $len && substr($text, $pos, 1) eq '"') {
                $pos++;
                my $closed = 0;
                while ($pos < $len) {
                    my $c = substr($text, $pos, 1);
                    if ($c eq '"') {
                        if ($pos + 1 < $len && substr($text, $pos + 1, 1) eq '"') {
                            $field .= '"';
                            $pos += 2;
                        } else {
                            $pos++;
                            $closed = 1;
                            last;
                        }
                    } else {
                        $field .= $c;
                        $pos++;
                    }
                }
                if (!$closed) { return undef; }
                if ($pos < $len) {
                    my $c = substr($text, $pos, 1);
                    if ($c eq ',') {
                        $pos++;
                        push @fields, $field;
                        next;
                    } elsif ($c eq "\n") {
                        $pos++;
                        push @fields, $field;
                        $record_done = 1;
                        last;
                    } else {
                        return undef;
                    }
                } else {
                    push @fields, $field;
                    $record_done = 1;
                    last;
                }
            } else {
                while ($pos < $len) {
                    my $c = substr($text, $pos, 1);
                    if ($c eq ',') {
                        $pos++;
                        push @fields, $field;
                        last;
                    } elsif ($c eq "\n") {
                        $pos++;
                        push @fields, $field;
                        $record_done = 1;
                        last;
                    } elsif ($c eq '"') {
                        return undef;
                    } else {
                        $field .= $c;
                        $pos++;
                    }
                }
                if ($pos >= $len && !$record_done) {
                    push @fields, $field;
                    $record_done = 1;
                }
                if ($record_done) { last; }
                # else continue to next field
            }
        }

        # Skip records that are a single empty field
        if (scalar(@fields) == 1 && $fields[0] eq '') {
            next;
        }

        push @records, \@fields;
    }

    return \@records;
}
