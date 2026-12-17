use strict;
use warnings;

my @single_ops = split //, '+-*/<>=!(){};';
my %single = map { $_ => 1 } @single_ops;
my @double_ops = ('==', '!=', '<=', '>=', '&&', '||');
my %double = map { $_ => 1 } @double_ops;

while (my $line = <STDIN>) {
    chomp $line;
    $line =~ s/\r$//;
    next if $line =~ /^[ \t]*$/;

    my @tokens;
    my $err;
    my $len = length $line;
    my $i = 0;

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
        }
        elsif ($c =~ /[0-9]/) {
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
        }
        elsif ($c eq '"') {
            my $j = $i + 1;
            my $ok = 0;
            my $errcol;
            while ($j < $len) {
                my $d = substr($line, $j, 1);
                if ($d eq '\\') {
                    if ($j + 1 >= $len) {
                        $errcol = $j + 1;
                        last;
                    }
                    my $e = substr($line, $j + 1, 1);
                    if ($e eq '"' || $e eq '\\' || $e eq 'n' || $e eq 't') {
                        $j += 2;
                    }
                    else {
                        $errcol = $j + 1;
                        last;
                    }
                }
                elsif ($d eq '"') {
                    $j++;
                    $ok = 1;
                    last;
                }
                else {
                    $j++;
                }
            }
            if (defined $errcol) {
                $err = $errcol;
                last;
            }
            if (!$ok) {
                $err = $col;
                last;
            }
            push @tokens, 'STR:' . substr($line, $i, $j - $i);
            $i = $j;
        }
        else {
            my $two = ($i + 1 < $len) ? substr($line, $i, 2) : '';
            if ($two ne '' && $double{$two}) {
                push @tokens, 'OP:' . $two;
                $i += 2;
            }
            elsif ($single{$c}) {
                push @tokens, 'OP:' . $c;
                $i++;
            }
            else {
                $err = $col;
                last;
            }
        }
    }

    if (defined $err) {
        print "ERR $err\n";
    }
    else {
        print join(' ', @tokens), "\n";
    }
}

exit 0;
