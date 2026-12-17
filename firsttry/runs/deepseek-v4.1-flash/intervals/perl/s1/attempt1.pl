use strict;
use warnings;

my $line = <STDIN>;
if (!defined $line) {
    exit 0;
}
chomp $line;
$line =~ s/^\s+|\s+$//g;
if ($line !~ /^-?\d+$/) {
    print "ERR\n";
    exit 0;
}
my $n = int($line);
if ($n < 0 || $n > 100000) {
    print "ERR\n";
    exit 0;
}

my @intervals;
for my $i (1..$n) {
    my $l = <STDIN>;
    if (!defined $l) {
        print "ERR\n";
        exit 0;
    }
    chomp $l;
    $l =~ s/^\s+|\s+$//g;
    my @parts = split /\s+/, $l;
    if (@parts != 2 || $parts[0] !~ /^-?\d+$/ || $parts[1] !~ /^-?\d+$/) {
        print "ERR\n";
        exit 0;
    }
    my ($a, $b) = (int($parts[0]), int($parts[1]));
    if ($a > $b) {
        print "ERR\n";
        exit 0;
    }
    push @intervals, [$a, $b];
}

if ($n == 0) {
    exit 0;
}

@intervals = sort { $a->[0] <=> $b->[0] || $a->[1] <=> $b->[1] } @intervals;

my @merged;
my ($cs, $ce) = @{$intervals[0]};
for my $i (1..$#intervals) {
    my ($s, $e) = @{$intervals[$i]};
    if ($s <= $ce + 1) {
        $ce = $e if $e > $ce;
    } else {
        push @merged, [$cs, $ce];
        ($cs, $ce) = ($s, $e);
    }
}
push @merged, [$cs, $ce];

for my $iv (@merged) {
    print "$iv->[0] $iv->[1]\n";
}

exit 0;
