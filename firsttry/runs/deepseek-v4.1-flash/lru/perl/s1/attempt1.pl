use strict;
use warnings;

my $capacity = <STDIN>;
$capacity = 0 unless defined $capacity;
chomp $capacity;
$capacity = 0 + $capacity;

my %cache;
my %order;   # key -> position
my $seq = 0;
my @heap;    # min-heap of [pos, key]
my $heap_size = 0;

sub heap_push {
    my ($pos, $key) = @_;
    $heap[$heap_size] = [$pos, $key];
    my $i = $heap_size;
    $heap_size++;
    while ($i > 0) {
        my $p = int(($i - 1) / 2);
        last if $heap[$p][0] <= $heap[$i][0];
        @$heap[$p, $i] = @$heap[$i, $p];
        $i = $p;
    }
}

sub heap_pop {
    my ($pos, $key) = @{$heap[0]};
    $heap_size--;
    if ($heap_size > 0) {
        $heap[0] = $heap[$heap_size];
        my $i = 0;
        while (1) {
            my $l = 2 * $i + 1;
            my $r = 2 * $i + 2;
            my $m = $i;
            $m = $l if $l < $heap_size && $heap[$l][0] < $heap[$m][0];
            $m = $r if $r < $heap_size && $heap[$r][0] < $heap[$m][0];
            last if $m == $i;
            @$heap[$i, $m] = @$heap[$m, $i];
            $i = $m;
        }
    }
    return ($pos, $key);
}

while (my $line = <STDIN>) {
    chomp $line;
    next if $line eq '';
    my @parts = split /\s+/, $line;
    my $cmd = shift @parts;
    if ($cmd eq 'GET') {
        my $k = $parts[0];
        if (exists $cache{$k}) {
            print $cache{$k}, "\n";
            $seq++;
            $order{$k} = $seq;
            heap_push($seq, $k);
        } else {
            print "-1\n";
        }
    } elsif ($cmd eq 'PUT') {
        my ($k, $v) = @parts;
        if ($capacity == 0) {
            next;
        }
        $cache{$k} = $v;
        $seq++;
        $order{$k} = $seq;
        heap_push($seq, $k);
        while (scalar(keys %cache) > $capacity) {
            my ($pos, $key) = heap_pop();
            next unless exists $cache{$key};
            next unless $order{$key} == $pos;
            delete $cache{$key};
            delete $order{$key};
            last;
        }
    }
}
exit 0;
