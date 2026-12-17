use strict;
use warnings;

my $LIMIT = 2**64;

while (defined(my $line = <STDIN>)) {
    chomp $line;
    my @tok = split / /, $line, -1;
    if (@tok != 3) {
        print "ERR\n";
        next;
    }
    my ($F, $T, $D) = @tok;

    my $ok = 1;

    # validate F
    my $fval;
    if ($F =~ /^[0-9]+$/ && $F !~ /^0/ && length($F) <= 2) {
        $fval = 0 + $F;
        $ok = 0 if $fval < 2 || $fval > 36;
    } else {
        $ok = 0;
    }

    # validate T
    my $tval;
    if ($ok) {
        if ($T =~ /^[0-9]+$/ && $T !~ /^0/ && length($T) <= 2) {
            $tval = 0 + $T;
            $ok = 0 if $tval < 2 || $tval > 36;
        } else {
            $ok = 0;
        }
    }

    if (!$ok) {
        print "ERR\n";
        next;
    }

    # validate D
    if ($D eq '') {
        print "ERR\n";
        next;
    }
    my $val = 0;
    my $overflow = 0;
    my $invalid = 0;
    my @digits = split //, $D;
    for my $ch (@digits) {
        my $d;
        if ($ch =~ /^[0-9]$/) {
            $d = ord($ch) - ord('0');
        } elsif ($ch =~ /^[a-zA-Z]$/) {
            $d = ord(lc $ch) - ord('a') + 10;
        } else {
            $invalid = 1;
            last;
        }
        if ($d >= $fval) {
            $invalid = 1;
            last;
        }
        if (!$overflow) {
            $val = $val * $fval + $d;
            if ($val >= $LIMIT) {
                $overflow = 1;
            }
        }
    }

    if ($invalid) {
        print "ERR\n";
        next;
    }
    if ($overflow) {
        print "OVERFLOW\n";
        next;
    }

    # convert val to base tval
    if ($val == 0) {
        print "0\n";
        next;
    }
    my @out;
    my $v = $val;
    while ($v > 0) {
        my $r = $v % $tval;
        push @out, $r < 10 ? chr(ord('0') + $r) : chr(ord('a') + $r - 10);
        $v = int($v / $tval);
    }
    print scalar(reverse(@out)), "\n";
}

exit 0;
