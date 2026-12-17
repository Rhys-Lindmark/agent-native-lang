use strict;
use warnings;

sub parse_base {
    my ($s) = @_;
    return undef unless defined $s;
    return undef unless $s =~ /^[0-9]+$/;
    return undef if length($s) > 1 && $s =~ /^0/;
    my $v = 0 + $s;
    return undef if $v < 2 || $v > 36;
    return $v;
}

sub digit_value {
    my ($c) = @_;
    if ($c =~ /^[0-9]$/) { return ord($c) - ord('0'); }
    if ($c =~ /^[a-z]$/) { return ord($c) - ord('a') + 10; }
    if ($c =~ /^[A-Z]$/) { return ord($c) - ord('A') + 10; }
    return -1;
}

sub to_base {
    my ($n, $base) = @_;
    return "0" if $n == 0;
    my @digits;
    my $chars = "0123456789abcdefghijklmnopqrstuvwxyz";
    while ($n > 0) {
        my $r = $n % $base;
        unshift @digits, substr($chars, $r, 1);
        $n = int($n / $base);
    }
    return join('', @digits);
}

my $LIMIT = 18446744073709551616; # 2^64

while (my $line = <STDIN>) {
    chomp $line;
    my @tok = split / /, $line, -1;
    if (@tok != 3) {
        print "ERR\n";
        next;
    }
    my ($fstr, $tstr, $dstr) = @tok;
    my $F = parse_base($fstr);
    my $T = parse_base($tstr);
    if (!defined $F || !defined $T) {
        print "ERR\n";
        next;
    }
    if ($dstr eq '') {
        print "ERR\n";
        next;
    }
    my $valid = 1;
    my @digits;
    for my $ch (split //, $dstr) {
        my $dv = digit_value($ch);
        if ($dv < 0 || $dv >= $F) {
            $valid = 0;
            last;
        }
        push @digits, $dv;
    }
    if (!$valid) {
        print "ERR\n";
        next;
    }
    my $val = 0;
    my $overflow = 0;
    for my $dv (@digits) {
        $val = $val * $F + $dv;
        if ($val >= $LIMIT) {
            $overflow = 1;
            last;
        }
    }
    if ($overflow) {
        print "OVERFLOW\n";
        next;
    }
    print to_base($val, $T), "\n";
}

exit 0;
