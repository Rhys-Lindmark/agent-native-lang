use strict;
use warnings;

my $first = <STDIN>;
if (!defined $first) {
    print "ERR\n";
    exit 0;
}
$first =~ s/\r?\n$//;
if ($first !~ /^([0-9]+) ([0-9]+)$/) {
    print "ERR\n";
    exit 0;
}
my ($R, $C) = ($1, $2);
if ($R < 1 || $R > 300 || $C < 1 || $C > 300) {
    print "ERR\n";
    exit 0;
}

my @grid;
for my $i (0 .. $R - 1) {
    my $line = <STDIN>;
    if (!defined $line) {
        print "ERR\n";
        exit 0;
    }
    $line =~ s/\r?\n$//;
    if (length($line) != $C) {
        print "ERR\n";
        exit 0;
    }
    if ($line =~ /[^.#SE]/) {
        print "ERR\n";
        exit 0;
    }
    push @grid, $line;
}

my ($sr, $sc, $er, $ec);
my $s_count = 0;
my $e_count = 0;
for my $r (0 .. $R - 1) {
    for my $c (0 .. $C - 1) {
        my $ch = substr($grid[$r], $c, 1);
        if ($ch eq 'S') {
            $s_count++;
            ($sr, $sc) = ($r, $c);
        } elsif ($ch eq 'E') {
            $e_count++;
            ($er, $ec) = ($r, $c);
        }
    }
}
if ($s_count != 1 || $e_count != 1) {
    print "ERR\n";
    exit 0;
}

my @dist;
for my $r (0 .. $R - 1) {
    $dist[$r] = [ (-1) x $C ];
}

my @queue = ([$sr, $sc]);
$dist[$sr][$sc] = 0;
my $head = 0;
my @dr = (-1, 1, 0, 0);
my @dc = (0, 0, -1, 1);
my $found = -1;

while ($head < @queue) {
    my ($r, $c) = @{ $queue[$head] };
    $head++;
    if ($r == $er && $c == $ec) {
        $found = $dist[$r][$c];
        last;
    }
    for my $d (0 .. 3) {
        my $nr = $r + $dr[$d];
        my $nc = $c + $dc[$d];
        next if $nr < 0 || $nr >= $R || $nc < 0 || $nc >= $C;
        next if $dist[$nr][$nc] != -1;
        my $ch = substr($grid[$nr], $nc, 1);
        next if $ch eq '#';
        $dist[$nr][$nc] = $dist[$r][$c] + 1;
        push @queue, [$nr, $nc];
    }
}

print "$found\n";
exit 0;
