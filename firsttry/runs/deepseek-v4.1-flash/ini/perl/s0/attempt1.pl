use strict;
use warnings;

my @lines;
while (defined(my $line = <STDIN>)) {
    chomp $line;
    push @lines, $line;
}

my %sections;          # section name -> { key -> value }
my %section_order;     # not needed, but keep track of existence
my $in_queries = 0;
my @queries;
my $error_line = 0;

my $name_re = qr/^[A-Za-z0-9_.-]+$/;

for my $i (0 .. $#lines) {
    my $lineno = $i + 1;
    my $raw = $lines[$i];

    if (!$in_queries) {
        if ($raw eq '---') {
            $in_queries = 1;
            next;
        }

        my $trimmed = $raw;
        $trimmed =~ s/^\s+//;
        $trimmed =~ s/\s+$//;

        if ($trimmed eq '') {
            next;
        }
        if ($trimmed =~ /^[;#]/) {
            next;
        }

        if ($trimmed =~ /^\[(.*)\]$/) {
            my $name = $1;
            $name =~ s/^\s+//;
            $name =~ s/\s+$//;
            if ($name !~ $name_re) {
                $error_line = $lineno;
                break;
            }
            if (!exists $sections{$name}) {
                $sections{$name} = {};
            }
            next;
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
                break;
            }

            # entry before any section header is invalid
            if (scalar(keys %sections) == 0) {
                $error_line = $lineno;
                break;
            }

            # find current section: the last declared section
            # We need to track current section as we parse.
            # Re-parse approach: better track current section.
            # But we already lost it. Let's restructure.
            # We'll handle below by tracking current section.
            # For now, this branch is placeholder.
        } else {
            $error_line = $lineno;
            break;
        }
    } else {
        push @queries, $raw;
    }
}

if ($error_line > 0) {
    print "ERR $error_line\n";
    exit 0;
}

# The above loop had a flaw: we need current section tracking during parse.
# Redo parse properly.

%sections = ();
my $current_section = undef;
$error_line = 0;
$in_queries = 0;
@queries = ();

for my $i (0 .. $#lines) {
    my $lineno = $i + 1;
    my $raw = $lines[$i];

    if (!$in_queries) {
        if ($raw eq '---') {
            $in_queries = 1;
            next;
        }

        my $trimmed = $raw;
        $trimmed =~ s/^\s+//;
        $trimmed =~ s/\s+$//;

        if ($trimmed eq '') {
            next;
        }
        if ($trimmed =~ /^[;#]/) {
            next;
        }

        if ($trimmed =~ /^\[(.*)\]$/) {
            my $name = $1;
            $name =~ s/^\s+//;
            $name =~ s/\s+$//;
            if ($name !~ $name_re) {
                $error_line = $lineno;
                break;
            }
            if (!exists $sections{$name}) {
                $sections{$name} = {};
            }
            $current_section = $name;
            next;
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
                break;
            }

            if (!defined $current_section) {
                $error_line = $lineno;
                break;
            }

            $sections{$current_section}{$key} = $val;
            next;
        }

        $error_line = $lineno;
        break;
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
