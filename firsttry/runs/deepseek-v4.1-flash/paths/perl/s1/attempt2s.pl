#!/usr/bin/perl
use strict;
use warnings;

my $MOD = 1000000007;

local $/;
my $input = <STDIN>;
my @tokens = split ' ', $input;

my $idx = 0;
my $N = $tokens[$idx++];
my $M = $tokens[$idx++];

my @edges;
for my $i (0 .. $M - 1) {
    my $u = $tokens[$idx++];
    my $v = $tokens[$idx++];
    my $w = $tokens[$idx++];
    push @edges, [$u, $v, $w];
}

my $Q = $tokens[$idx++];
my @queries;
for my $i (0 .. $Q - 1) {
    my $s = $tokens[$idx++];
    my $t = $tokens[$idx++];
    push @queries, [$s, $t];
}

my @adj;
for my $i (0 .. $N) {
    $adj[$i] = [];
}
for my $e (@edges) {
    my ($u, $v, $w) = @$e;
    push @{$adj[$u]}, [$v, $w];
}

my $INF = 1e18;

for my $q (@queries) {
    my ($s, $t) = @$q;
    
    my @dist = ($INF) x ($N + 1);
    my @count = (0) x ($N + 1);
    my @visited = (0) x ($N + 1);
    
    $dist[$s] = 0;
    $count[$s] = 1;
    
    for my $iter (1 .. $N) {
        my $u = -1;
        my $best = $INF;
        for my $i (1 .. $N) {
            if (!$visited[$i] && $dist[$i] < $best) {
                $best = $dist[$i];
                $u = $i;
            }
        }
        last if $u == -1;
        $visited[$u] = 1;
        
        for my $edge (@{$adj[$u]}) {
            my ($v, $w) = @$edge;
            next if $visited[$v];
            my $nd = $dist[$u] + $w;
            if ($nd < $dist[$v]) {
                $dist[$v] = $nd;
                $count[$v] = $count[$u];
            } elsif ($nd == $dist[$v]) {
                $count[$v] = ($count[$v] + $count[$u]) % $MOD;
            }
        }
    }
    
    if ($dist[$t] >= $INF) {
        print "-1 0\n";
    } else {
        print "$dist[$t] $count[$t]\n";
    }
}

exit 0;
