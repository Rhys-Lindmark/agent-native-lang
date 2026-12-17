use strict;
use warnings;

my $input = do { local $/; <STDIN> };
$input = '' unless defined $input;

sub parse_csv {
    my ($text) = @_;
    my @records;
    my $len = length($text);
    my $pos = 0;

    while ($pos < $len) {
        my @fields;
        my $record_done = 0;
        my $empty_record = 0;

        # Detect empty line (single empty field)
        if (substr($text, $pos, 1) eq "\n") {
            $pos++;
            next;
        }

        while (1) {
            my $field = '';
            if ($pos < $len && substr($text, $pos, 1) eq '"') {
                # quoted field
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
                            break;
                        }
                    } else {
                        $field .= $c;
                        $pos++;
                    }
                }
                if (!$closed) {
                    return undef;
                }
                # After closing quote, must be comma, newline, or EOF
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
                        break;
                    } else {
                        return undef;
                    }
                } else {
                    push @fields, $field;
                    $record_done = 1;
                    break;
                }
            } else {
                # unquoted field
                my $saw_char = 0;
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
                        $saw_char = 1;
                    }
                }
                if ($pos >= $len) {
                    push @fields, $field;
                    $record_done = 1;
                }
                if ($record_done) {
                    break;
                }
                # if we broke due to comma, continue to next field
            }
        }

        push @records, \@fields;
    }

    return \@records;
}

my @records = eval { parse_csv($input) };
if (!defined $records) {
    print "ERR\n";
    exit 0;
}

my $header_line = shift @records;
if (!defined $header_line) {
    print "ERR\n";
    exit 0;
}

my @header = @$header_line;
my %hdr_idx;
for my $i (0 .. $#header) {
    if (exists $hdr_idx{$header[$i]}) {
        print "ERR\n";
        exit 0;
    }
    $hdr_idx{$header[$i]} = $i;
}

my $g = $header[0];
my $v = $header[1];

if (!defined $g || !defined $v || $g eq '' || $v eq '' || $g eq $v) {
    print "ERR\n";
    exit 0;
}

# Validate header names? They must include G and V, which is given by first line.
# But the first line is "G V" - the names themselves.
# Actually the first line gives names G and V (the column names). We must check
# that header contains both.
my $gi = $hdr_idx{$g};
my $vi = $hdr_idx{$v};
if (!defined $gi || !defined $vi) {
    print "ERR\n";
    exit 0;
}

my $ncols = scalar @header;
my %sums;
my $has_data = 0;

for my $rec (@records) {
    my @f = @$rec;
    if (scalar @f != $ncols) {
        print "ERR\n";
        exit 0;
    }
    my $val = $f[$vi];
    if ($val !~ /^-?\d+$/) {
        print "ERR\n";
        exit 0;
    }
    my $key = $f[$gi];
    $sums{$key} += $val + 0;
    $has_data = 1;
}

if ($has_data) {
    for my $k (sort { $a cmp $b } keys %sums) {
        print "$k\t$sums{$k}\n";
    }
}

exit 0;
