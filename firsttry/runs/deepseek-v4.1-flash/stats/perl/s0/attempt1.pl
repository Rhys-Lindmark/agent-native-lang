use strict;
use warnings;

my @nums;
my $line_no = 0;
my $invalid_at;

while (my $line = <STDIN>) {
    $line_no++;
    # remove trailing newline if present (last line may lack it)
    chomp $line;

    # empty line: skip (but still counts as a line number)
    next if $line eq '';

    # must match: optional '-' followed by one or more digits, nothing else
    if ($line !~ /\A-?[0-9]+\z/) {
        $invalid_at = $line_no;
        last;
    }

    # check range
    my $v = $line + 0;
    if ($v < -1000000000 || $v > 1000000000) {
        $invalid_at = $line_no;
        last;
    }

    push @nums, $v;
}

if (defined $invalid_at) {
    print "ERR $invalid_at\n";
    exit 0;
}

if (@nums == 0) {
    print "EMPTY\n";
    exit 0;
}

my $sum = 0;
$sum += $_ for @nums;

my @sorted = sort { $a <=> $b } @nums;
my $min = $sorted[0];
my $max = $sorted[-1];
my $count = scalar @nums;
my $median = $sorted[int(($count - 1) / 2)];

# mean as reduced fraction sum/count
my $p = $sum;
my $q = $count;
# reduce by gcd
sub gcd {
    my ($a, $b) = @_;
    $a = abs($a);
    $b = abs($b);
    while ($b != 0) {
        ($a, $b) = ($b, $a % $b);
    }
    return $a;
}
my $g = gcd($p, $q);
$p = int($p / $g);
$q = int($q / $g);

if ($q < 0) {
    $p = -$p;
    $q = -$q;
}

print "sum $sum\n";
print "min $min max $max\n";
print "median $median\n";
print "mean $p/$q\n";

exit 0;
