#!/usr/bin/perl
use strict;
use warnings;

my $MOD = 1000000007;

# Read all input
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

# Build adjacency list
my @adj;
for my $i (0 .. $N) {
    $adj[$i] = [];
}
for my $e (@edges) {
    my ($u, $v, $w) = @$e;
    push @{$adj[$u]}, [$v, $w];
}

# Dijkstra for each query source
for my $q (@queries) {
    my ($s, $t) = @$q;
    
    my @dist = (undef) x ($N + 1);
    my @count = (0) x ($N + 1);
    
    $dist[$s] = 0;
    $count[$s] = 1;
    
    # Priority queue as array of [dist, node]
    my @pq = ([0, $s]);
    
    while (@pq) {
        # Extract min
        my $min_idx = 0;
        for my $i (1 .. $#pq) {
            if ($pq[$i][0] < $pq[$min_idx][0]) {
                $min_idx = $i;
            }
        }
        my $item = splice(@pq, $min_idx, 1);
        my ($d, $u) = @{$item->[0]};
        
        next if defined $dist[$u] && $dist[$u] < $d;
        
        for my $edge (@{$adj[$u]}) {
            my ($v, $w) = @$edge;
            my $nd = $d + $w;
            
            if (!defined $dist[$v] || $nd < $dist[$v]) {
                $dist[$v] = $nd;
                $count[$v] = $count[$u];
                push @pq, [$nd, $v];
            } elsif ($nd == $dist[$v]) {
                $count[$v] = ($count[$v] + $count[$u]) % $MOD;
            }
        }
    }
    
    if (!defined $dist[$t]) {
        print "-1 0\n";
    } else {
        print "$dist[$t] $count[$t]\n";
    }
}

exit 0;
