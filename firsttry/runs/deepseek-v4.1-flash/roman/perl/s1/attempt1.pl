use strict;
use warnings;

my %val = (
    'I'=>1, 'V'=>5, 'X'=>10, 'L'=>50, 'C'=>100, 'D'=>500, 'M'=>1000
);

sub to_roman {
    my ($n) = @_;
    if ($n < 1 || $n > 3999) { return undef; }
    my @table = (
        [1000,'M'], [900,'CM'], [500,'D'], [400,'CD'],
        [100,'C'], [90,'XC'], [50,'L'], [40,'XL'],
        [10,'X'], [9,'IX'], [5,'V'], [4,'IV'], [1,'I']
    );
    my $s = '';
    for my $p (@table) {
        my ($v, $r) = @$p;
        while ($n >= $v) {
            $s .= $r;
            $n -= $v;
        }
    }
    return $s;
}

sub from_roman {
    my ($s) = @_;
    if ($s !~ /^[IVXLCDM]+$/) { return undef; }
    my $n = 0;
    my $len = length($s);
    for (my $i = 0; $i < $len; $i++) {
        my $c = substr($s, $i, 1);
        my $v = $val{$c};
        my $next = ($i + 1 < $len) ? $val{substr($s, $i+1, 1)} : 0;
        if ($v < $next) {
            $n -= $v;
        } else {
            $n += $v;
        }
    }
    if ($n < 1 || $n > 3999) { return undef; }
    # Verify canonical: to_roman(n) must equal s
    my $canon = to_roman($n);
    if (!defined($canon) || $canon ne $s) { return undef; }
    return $n;
}

while (my $line = <STDIN>) {
    $line =~ s/\r?\n$//;
    if ($line =~ /^\s*$/) { next; }
    my @toks = split / /, $line;
    my $cmd = $toks[0];
    my $ok = 0;
    if ($cmd eq 'toroman' && @toks == 2) {
        my $arg = $toks[1];
        if ($arg =~ /^[1-9][0-9]*$/ && length($arg) <= 4) {
            my $r = to_roman(int($arg));
            if (defined $r) { print "$r\n"; $ok = 1; }
        }
    } elsif ($cmd eq 'fromroman' && @toks == 2) {
        my $n = from_roman($toks[1]);
        if (defined $n) { print "$n\n"; $ok = 1; }
    } elsif ($cmd eq 'add' && @toks == 3) {
        my $a = from_roman($toks[1]);
        my $b = from_roman($toks[2]);
        if (defined $a && defined $b) {
            my $sum = $a + $b;
            my $r = to_roman($sum);
            if (defined $r) { print "$r\n"; $ok = 1; }
        }
    }
    if (!$ok) { print "ERR\n"; }
}
exit 0;
