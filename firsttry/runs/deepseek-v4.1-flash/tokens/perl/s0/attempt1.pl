use strict;
use warnings;

my @ops2 = ('==', '!=', '<=', '>=', '&&', '||');
my %ops1 = map { $_ => 1 } split //, '+-*/<>=!(){};';

while (my $line = <STDIN>) {
    chomp $line;
    $line =~ s/\r$//;
    next if $line =~ /^[ \t]*$/;

    my @tokens;
    my $len = length $line;
    my $i = 0;
    my $err;

    while ($i < $len) {
        my $c = substr($line, $i, 1);
        if ($c eq ' ' || $c eq "\t") {
            $i++;
            next;
        }
        my $col = $i + 1;

        if ($c =~ /[A-Za-z_]/) {
            my $j = $i + 1;
            while ($j < $len && substr($line, $j, 1) =~ /[A-Za-z0-9_]/) {
                $j++;
            }
            push @tokens, 'ID:' . substr($line, $i, $j - $i);
            $i = $j;
            next;
        }

        if ($c =~ /[0-9]/) {
            my $j = $i;
            while ($j < $len && substr($line, $j, 1) =~ /[0-9]/) {
                $j++;
            }
            if ($j < $len && substr($line, $j, 1) =~ /[A-Za-z_]/) {
                $err = $col;
                last;
            }
            push @tokens, 'INT:' . substr($line, $i, $j - $i);
            $i = $j;
            next;
        }

        if ($c eq '"') {
            my $j = $i + 1;
            my $closed = 0;
            my $bad = 0;
            while ($j < $len) {
                my $d = substr($line, $j, 1);
                if ($d eq '\\') {
                    if ($j + 1 >= $len) {
                        $bad = $j + 1;
                        last;
                    }
                    my $e = substr($line, $j + 1, 1);
                    if ($e eq '"' || $e eq '\\' || $e eq 'n' || $e eq 't') {
                        $j += 2;
                    } else {
                        $bad = $j + 1;
                        last;
                    }
                } elsif ($d eq '"') {
                    $closed = 1;
                    $j++;
                    last;
                } else {
                    $j++;
                }
            }
            if (defined $bad) {
                $err = $bad;
                last;
            }
            if (!$closed) {
                $err = $col;
                last;
            }
            push @tokens, 'STR:' . substr($line, $i, $j - $i);
            $i = $j;
            next;
        }

        my $two = ($i + 1 < $len) ? substr($line, $i, 2) : '';
        my $matched = 0;
        for my $op (@ops2) {
            if ($two eq $op) {
                push @tokens, 'OP:' . $op;
                $i += 2;
                $matched = 1;
                last;
            }
        }
        next if $matched;

        if ($ops1{$c}) {
            push @tokens, 'OP:' . $c;
            $i++;
            next;
        }

        $err = $col;
        last;
    }

    if (defined $err) {
        print "ERR $err\n";
    } else {
        print join(' ', @tokens), "\n";
    }
}

exit 0;
