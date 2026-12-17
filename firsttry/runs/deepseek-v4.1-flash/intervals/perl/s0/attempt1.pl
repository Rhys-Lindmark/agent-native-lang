#!/usr/bin/perl
use strict;
use warnings;

my $line = <STDIN>;
exit 0 unless defined $line;
$line =~ s/^\s+|\s+$//g;
my $n = $line;

if ($n == 0) {
    exit 0;
}

my @intervals;
for (my $i = 0; $i < $n; $i++) {
    my $l = <STDIN>;
    last unless defined $l;
    $l =~ s/^\s+|\s+$//g;
    next if $l eq '';
    my ($a, $b) = split /\s+/, $l;
    push @intervals, [$a + 0, $b + 0];
}

@intervals = sort { $a->[0] <=> $b->[0] || $a->[1] <=> $b->[1] } @intervals;

my @merged;
for my $iv (@intervals) {
    if (!@merged) {
        push @merged, [$iv->[0], $iv->[1]];
    } else {
        my $last = $merged[-1];
        if ($iv->[0] <= $last->[1] + 1) {
            $last->[1] = $iv->[1] if $iv->[1] > $last->[1];
        } else {
            push @merged, [$iv->[0], $iv->[1]];
        }
    }
}

for my $m (@merged) {
    print "$m->[0] $m->[1]\n";
}

exit 0;
