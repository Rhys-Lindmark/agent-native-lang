use strict;
use warnings;

my @tok;
{
    local $/;
    my $data = <STDIN>;
    @tok = split ' ', $data;
}

my $idx = 0;
my $N = int($tok[$idx++]);
my $M = int($tok[$idx++]);

my @edges;
for (my $i = 0; $i < $M; $i++) {
    my $u = int($tok[$idx++]);
    my $v = int($tok[$idx++]);
    my $w = int($tok[$idx++]);
    push @edges, [$u, $v, $w];
}

my $Q = int($tok[$idx++]);
my @queries;
for (my $i = 0; $i < $Q; $i++) {
    my $s = int($tok[$idx++]);
    my $t = int($tok[$idx++]);
    push @queries, [$s, $t];
}

my $MOD = 1000000007;
my $INF = 1 << 62;

# Build adjacency list
my @adj;
for (my $i = 0; $i <= $N; $i++) {
    $adj[$i] = [];
}
for my $e (@edges) {
    push $adj[$e->[0]], [$e->[1], $e->[2]];
}

for my $q (@queries) {
    my ($s, $t) = @$q;
    
    my @dist = ($INF) x ($N + 1);
    my @cnt = (0) x ($N + 1);
    my @visited = (0) x ($N + 1);
    
    $dist[$s] = 0;
    $cnt[$s] = 1;
    
    # Dijkstra with path counting
    # Use a simple priority queue via array of buckets? N <= 3000, M <= 10000, Q <= 10
    # Simple O(N^2) Dijkstra is fine: 3000^2 * 10 = 9*10^7... might be slow in Perl
    # Use binary heap instead
    
    my @heap; # [dist, node]
    push @heap, [0, $s];
    
    while (@heap) {
        # pop min
        my $min_i = 0;
        for (my $i = 1; $i < @heap; $i++) {
            if ($heap[$i][0] < $heap[$min_i][0]) {
                $min_i = $i;
            }
        }
        my ($d, $u) = @{$heap[$min_i]};
        $heap[$min_i] = $heap[-1];
        pop @heap;
        
        if ($visited[$u]) { next; }
        $visited[$u] = 1;
        
        if ($d > $dist[$u]) { next; }
        
        for my $e (@{$adj[$u]}) {
            my ($v, $w) = @$e;
            my $nd = $d + $w;
            if ($nd < $dist[$v]) {
                $dist[$v] = $nd;
                $cnt[$v] = $cnt[$u];
                push @heap, [$nd, $v];
            } elsif ($nd == $dist[$v]) {
                $cnt[$v] = ($cnt[$v] + $cnt[$u]) % $MOD;
            }
        }
    }
    
    if ($dist[$t] >= $INF) {
        print "-1 0\n";
    } else {
        print "$dist[$t] $cnt[$t]\n";
    }
}

exit 0;
