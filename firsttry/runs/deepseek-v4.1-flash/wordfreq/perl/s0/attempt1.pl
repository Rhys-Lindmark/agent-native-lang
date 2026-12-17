#!/usr/bin/perl
use strict;
use warnings;

my $first = <STDIN>;
if (!defined $first) {
    print "ERR\n";
    exit 0;
}
chomp $first;
$first =~ s/\r$//;
if ($first !~ /^\d+$/) {
    print "ERR\n";
    exit 0;
}
my $k = int($first);
if ($k < 0 || $k > 1000) {
    print "ERR\n";
    exit 0;
}

my %count;
while (defined(my $line = <STDIN>)) {
    $line =~ s/\r?\n$//;
    $line = lc $line;
    while ($line =~ /([a-z0-9]+)/g) {
        $count{$1}++;
    }
}

my @words = sort {
    $count{$b} <=> $count{$a}
        or $a cmp $b
} keys %count;

my $limit = $k < @words ? $k : scalar @words;
for my $i (0 .. $limit - 1) {
    print "$words[$i] $count{$words[$i]}\n";
}

exit 0;
