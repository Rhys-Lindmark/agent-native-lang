#!/usr/bin/perl
use strict;
use warnings;

my $k_line = <STDIN>;
my $k = 0;
if (defined $k_line) {
    chomp $k_line;
    $k_line =~ s/^\s+|\s+$//g;
    if ($k_line =~ /^\d+$/) {
        $k = int($k_line);
    }
}

my %count;
while (my $line = <STDIN>) {
    $line = lc $line;
    my @words = $line =~ /([a-z0-9]+)/g;
    $count{$_}++ for @words;
}

my @sorted = sort {
    $count{$b} <=> $count{$a}
    or $a cmp $b
} keys %count;

my $limit = $k < @sorted ? $k : scalar @sorted;
for my $i (0 .. $limit - 1) {
    print "$sorted[$i] $count{$sorted[$i]}\n";
}

exit 0;
