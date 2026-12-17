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

my @adj;
my @radj;
for (my $i = 0; $i <= $N; $i++) {
    $adj[$i] = [];
    $radj[$i] = [];
}
for my $e (@edges) {
    push $adj[$e->[0]], [$e->[1], $e->[2]];
    push $radj[$e->[1]], [$e->[0], $e->[2]];
}

for my $q (@queries) {
    my ($s, $t) = @$q;
    
    my @dist = ($INF) x ($N + 1);
    my @cnt = (0) x ($N + 1);
    my @visited = (0) x ($N + 1);
    
    $dist[$s] = 0;
    $cnt[$s] = 1;
    
    # Binary heap of [dist, node]
    my @heap;
    my $hsize = 0;
    
    my $push = sub {
        my ($d, $u) = @_;
        my $i = $hsize++;
        $heap[$i] = [$d, $u];
        while ($i > 0) {
            my $p = int(($i - 1) / 2);
            if ($heap[$p][0] > $heap[$i][0]) {
                my $tmp = $heap[$p];
                $heap[$p] = $heap[$i];
                $heap[$i] = $tmp;
                $i = $p;
            } else {
                last;
            }
        }
    };
    
    my $pop = sub {
        my $top = $heap[0];
        $hsize--;
        $heap[0] = $heap[$hsize];
        my $i = 0;
        while (1) {
            my $l = 2 * $i + 1;
            my $r = 2 * $i + 2;
            my $m = $i;
            if ($l < $hsize && $heap[$l][0] < $heap[$m][0]) { $m = $l; }
            if ($r < $hsize && $heap[$r][0] < $heap[$m][0]) { $m = $r; }
            if ($m != $i) {
                my $tmp = $heap[$m];
                $heap[$m] = $heap[$i];
                $heap[$i] = $tmp;
                $i = $m;
            } else {
                last;
            }
        }
        return $top;
    };
    
    $push->(0, $s);
    
    while ($hsize > 0) {
        my ($d, $u) = @{$pop->()};
        
        if ($visited[$u]) { next; }
        $visited[$u] = 1;
        
        if ($u != $s) {
            my $c = 0;
            for my $e (@{$radj[$u]}) {
                my ($p, $w) = @$e;
                if ($visited[$p] && $dist[$p] + $w == $dist[$u]) {
                    $c = ($c + $cnt[$p]) % $MOD;
                }
            }
            $cnt[$u] = $c;
        }
        
        for my $e (@{$adj[$u]}) {
            my ($v, $w) = @$e;
            my $nd = $dist[$u] + $w;
            if ($nd < $dist[$v]) {
                $dist[$v] = $nd;
                $push->($nd, $v);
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
