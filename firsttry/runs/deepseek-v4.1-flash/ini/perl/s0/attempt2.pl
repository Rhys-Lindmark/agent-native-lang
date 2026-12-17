use strict;
use warnings;

my @lines;
while (defined(my $line = <STDIN>)) {
    chomp $line;
    push @lines, $line;
}

my %sections;
my $current_section;
my $in_queries = 0;
my @queries;
my $error_line = 0;

my $name_re = qr/^[A-Za-z0-9_.-]+$/;

PARSE: for my $i (0 .. $#lines) {
    my $lineno = $i + 1;
    my $raw = $lines[$i];

    if (!$in_queries) {
        if ($raw eq '---') {
            $in_queries = 1;
            next PARSE;
        }

        my $trimmed = $raw;
        $trimmed =~ s/^\s+//;
        $trimmed =~ s/\s+$//;

        if ($trimmed eq '') {
            next PARSE;
        }
        if ($trimmed =~ /^[;#]/) {
            next PARSE;
        }

        if ($trimmed =~ /^\[(.*)\]$/) {
            my $name = $1;
            $name =~ s/^\s+//;
            $name =~ s/\s+$//;
            if ($name !~ $name_re) {
                $error_line = $lineno;
                last PARSE;
            }
            if (!exists $sections{$name}) {
                $sections{$name} = {};
            }
            $current_section = $name;
            next PARSE;
        }

        if (index($trimmed, '=') >= 0) {
            my $eqpos = index($trimmed, '=');
            my $key = substr($trimmed, 0, $eqpos);
            my $val = substr($trimmed, $eqpos + 1);
            $key =~ s/^\s+//;
            $key =~ s/\s+$//;
            $val =~ s/^\s+//;
            $val =~ s/\s+$//;

            if ($key !~ $name_re) {
                $error_line = $lineno;
                last PARSE;
            }

            if (!defined $current_section) {
                $error_line = $lineno;
                last PARSE;
            }

            $sections{$current_section}{$key} = $val;
            next PARSE;
        }

        $error_line = $lineno;
        last PARSE;
    } else {
        push @queries, $raw;
    }
}

if ($error_line > 0) {
    print "ERR $error_line\n";
    exit 0;
}

for my $q (@queries) {
    my ($cmd, $rest) = split(/ /, $q, 2);
    if ($cmd eq 'GET') {
        my ($sec, $key) = split(/ /, $rest, 2);
        if (!exists $sections{$sec} || !exists $sections{$sec}{$key}) {
            print "MISSING\n";
        } else {
            print $sections{$sec}{$key}, "\n";
        }
    } elsif ($cmd eq 'KEYS') {
        my $sec = $rest;
        if (!exists $sections{$sec}) {
            print "MISSING\n";
        } else {
            my @ks = sort keys %{$sections{$sec}};
            if (@ks == 0) {
                print "(none)\n";
            } else {
                print join(' ', @ks), "\n";
            }
        }
    }
}

exit 0;
