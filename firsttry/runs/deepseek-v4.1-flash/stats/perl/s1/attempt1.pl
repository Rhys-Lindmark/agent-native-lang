use strict;
use warnings;

my @nums;
my $line_no = 0;
my $err = 0;

while (my $line = <STDIN>) {
    $line_no++;
    $line =~ s/\r?\n\z//;
    next if $line eq '';
    if ($line !~ /\A-?[0-9]+\z/) {
        print "ERR $line_no\n";
        $err = 1;
        last;
    }
    my $v = $line + 0;
    if ($v < -1000000000 || $v > 1000000000) {
        print "ERR $line_no\n";
        $err = 1;
        last;
    }
    push @nums, $v;
}

if (!$err) {
    if (@nums == 0) {
        print "EMPTY\n";
    } else {
        my $sum = 0;
        $sum += $_ for @nums;
        my @sorted = sort { $a <=> $b } @nums;
        my $min = $sorted[0];
        my $max = $sorted[-1];
        my $n = scalar @nums;
        my $median = $sorted[int(($n - 1) / 2)];
        my $p = $sum;
        my $q = $n;
        my $g = gcd(abs($p), $q);
        $p = int($p / $g);
        $q = int($q / $g);
        print "sum $sum\n";
        print "min $min max $max\n";
        print "median $median\n";
        print "mean $p/$q\n";
    }
}

sub gcd {
    my ($a, $b) = @_;
    while ($b) {
        ($a, $b) = ($b, $a % $b);
    }
    return $a;
}

exit 0;
