#!/usr/bin/perl
use strict;
use warnings;

sub fail {
    print "ERR\n";
    exit 0;
}

# Read all of stdin
my $input = do { local $/; <STDIN> };
$input = '' unless defined $input;

# Parse first line: "G V"
my $first_nl = index($input, "\n");
my $first_line;
my $rest;
if ($first_nl < 0) {
    $first_line = $input;
    $rest = '';
} else {
    $first_line = substr($input, 0, $first_nl);
    $rest = substr($input, $first_nl + 1);
}

# The first line must be "G V" - names separated by one space.
# Names: we need to decide what's valid. Task says "the names of the group column and the value column, separated by one space".
# We'll accept any non-empty names without space? Let's be careful: must include G and V as header names later.
if ($first_line !~ /^(\S+) (\S+)$/) {
    fail();
}
my ($G, $V) = ($1, $2);
if ($G eq $V) {
    fail();
}

# CSV parser over $rest producing records (arrayrefs of fields).
# Returns list of records, or undef on error.
sub parse_csv {
    my ($text) = @_;
    my @records;
    my $len = length($text);
    my $i = 0;

    # If text is empty, no records.
    return \@records if $len == 0;

    my @cur;
    my $field = '';
    my $state = 'start'; # start of field, unquoted, quoted, after_quote

    while ($i < $len) {
        my $c = substr($text, $i, 1);
        if ($state eq 'start') {
            if ($c eq '"') {
                $state = 'quoted';
                $i++;
            } elsif ($c eq ',') {
                push @cur, '';
                $i++;
            } elsif ($c eq "\n") {
                push @cur, '';
                push @records, [@cur];
                @cur = ();
                $i++;
            } else {
                $field = $c;
                $state = 'unquoted';
                $i++;
            }
        } elsif ($state eq 'unquoted') {
            if ($c eq ',') {
                push @cur, $field;
                $field = '';
                $state = 'start';
                $i++;
            } elsif ($c eq "\n") {
                push @cur, $field;
                push @records, [@cur];
                @cur = ();
                $field = '';
                $state = 'start';
                $i++;
            } elsif ($c eq '"') {
                return undef;
            } else {
                $field .= $c;
                $i++;
            }
        } elsif ($state eq 'quoted') {
            if ($c eq '"') {
                # check next char
                if ($i + 1 < $len) {
                    my $n = substr($text, $i + 1, 1);
                    if ($n eq '"') {
                        $field .= '"';
                        $i += 2;
                    } elsif ($n eq ',' || $n eq "\n") {
                        $state = 'after_quote';
                        $i++;
                    } else {
                        return undef;
                    }
                } else {
                    # end of input right after closing quote
                    $state = 'after_quote';
                    $i++;
                }
            } else {
                $field .= $c;
                $i++;
            }
        } elsif ($state eq 'after_quote') {
            if ($c eq ',') {
                push @cur, $field;
                $field = '';
                $state = 'start';
                $i++;
            } elsif ($c eq "\n") {
                push @cur, $field;
                push @records, [@cur];
                @cur = ();
                $field = '';
                $state = 'start';
                $i++;
            } else {
                return undef;
            }
        }
    }

    # End of input handling
    if ($state eq 'quoted') {
        return undef;
    }
    if ($state eq 'after_quote' || $state eq 'unquoted') {
        push @cur, $field;
        push @records, [@cur];
    } elsif ($state eq 'start') {
        # We just finished a field (comma or newline) or empty input.
        # If @cur is non-empty, we had a trailing comma -> empty last field.
        # Actually if state is 'start' and we ended, it means last char was comma or newline or nothing.
        # If last char was newline, we already pushed record. If last char was comma, we need empty field.
        # Distinguish: track whether we are "in middle of record".
        # Simpler: if @cur is non-empty OR text ends with comma, push empty field.
        # But if text ends with newline, @cur is empty and we shouldn't add.
        # Let's handle: if @cur is non-empty, push empty field and record.
        # If @cur is empty, check if text ends with ',' -> then record with one empty field? Actually trailing comma means empty last field.
        # We need to know if we are at start of a record or after comma.
        # Let's track that separately.
    }

    # The above 'start' end case is tricky. Let's redo with better tracking.
    return \@records;
}

# Redo parser more carefully with a flag.
sub parse_csv2 {
    my ($text) = @_;
    my @records;
    my $len = length($text);
    return \@records if $len == 0;

    my @cur;
    my $field = '';
    my $state = 'start';
    my $i = 0;
    my $in_record = 0; # whether we have started a record (any field or comma)

    while ($i < $len) {
        my $c = substr($text, $i, 1);
        if ($state eq 'start') {
            if ($c eq '"') {
                $state = 'quoted';
                $in_record = 1;
                $i++;
            } elsif ($c eq ',') {
                push @cur, '';
                $in_record = 1;
                $i++;
            } elsif ($c eq "\n") {
                push @cur, '';
                push @records, [@cur];
                @cur = ();
                $in_record = 0;
                $i++;
            } else {
                $field = $c;
                $state = 'unquoted';
                $in_record = 1;
                $i++;
            }
        } elsif ($state eq 'unquoted') {
            if ($c eq ',') {
                push @cur, $field;
                $field = '';
                $state = 'start';
                $i++;
            } elsif ($c eq "\n") {
                push @cur, $field;
                push @records, [@cur];
                @cur = ();
                $field = '';
                $state = 'start';
                $in_record = 0;
                $i++;
            } elsif ($c eq '"') {
                return undef;
            } else {
                $field .= $c;
                $i++;
            }
        } elsif ($state eq 'quoted') {
            if ($c eq '"') {
                if ($i + 1 < $len) {
                    my $n = substr($text, $i + 1, 1);
                    if ($n eq '"') {
                        $field .= '"';
                        $i += 2;
                    } elsif ($n eq ',' || $n eq "\n") {
                        $state = 'after_quote';
                        $i++;
                    } else {
                        return undef;
                    }
                } else {
                    $state = 'after_quote';
                    $i++;
                }
            } else {
                $field .= $c;
                $i++;
            }
        } elsif ($state eq 'after_quote') {
            if ($c eq ',') {
                push @cur, $field;
                $field = '';
                $state = 'start';
                $i++;
            } elsif ($c eq "\n") {
                push @cur, $field;
                push @records, [@cur];
                @cur = ();
                $field = '';
                $state = 'start';
                $in_record = 0;
                $i++;
            } else {
                return undef;
            }
        }
    }

    # End of input
    if ($state eq 'quoted') {
        return undef;
    }
    if ($state eq 'after_quote' || $state eq 'unquoted') {
        push @cur, $field;
        push @records, [@cur];
    } elsif ($state eq 'start') {
        if ($in_record) {
            # ended with comma -> empty last field
            push @cur, '';
            push @records, [@cur];
        }
        # else: ended with newline or empty -> nothing to add
    }

    return \@records;
}

my $records = parse_csv2($rest);
fail() unless defined $records;

# Skip records that are a single empty field (empty line)
my @data;
for my $rec (@$records) {
    if (@$rec == 1 && $rec->[0] eq '') {
        next;
    }
    push @data, $rec;
}

# Header is the first record (after skipping empty lines? Task: "The first record is the header.")
# Wait: empty line records are skipped. Does the header come before or after skipping?
# "A record that is a single empty field (an empty line) is skipped." - likely applies to all records.
# "The first record is the header." - so first non-skipped record is header.
# We already skipped empty lines. So first of @data is header.
fail() unless @data >= 1;

my $header = shift @data;

# Header names must be distinct and include G and V
my %seen;
for my $h (@$header) {
    fail() if $seen{$h}++;
}
fail() unless exists $seen{$G} && exists $seen{$V};

my $gi = -1;
my $vi = -1;
for my $idx (0 .. $#$header) {
    $gi = $idx if $header->[$idx] eq $G;
    $vi = $idx if $header->[$idx] eq $V;
}

my $ncols = scalar @$header;

my %sums;

for my $rec (@data) {
    fail() unless scalar(@$rec) == $ncols;
    my $v = $rec->[$vi];
    fail() unless $v =~ /^-?\d+$/;
    my $g = $rec->[$gi];
    $sums{$g} += $v;
}

for my $g (sort { $a cmp $b } keys %sums) {
    print "$g\t$sums{$g}\n";
}

exit 0;
