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
if ($first !~ /^(\d+) (\d+)$/) {
    print "ERR\n";
    exit 0;
}
my ($R, $C) = ($1 + 0, $2 + 0);
if ($R < 1 || $R > 300 || $C < 1 || $C > 300) {
    print "ERR\n";
    exit 0;
}

my @grid;
my $s_count = 0;
my $e_count = 0;
my ($sr, $sc, $er, $ec);

for my $i (0 .. $R - 1) {
    my $line = <STDIN>;
    if (!defined $line) {
        print "ERR\n";
        exit 0;
    }
    chomp $line;
    $line =~ s/\r$//;
    if (length($line) != $C) {
        print "ERR\n";
        exit 0;
    }
    if ($line =~ /[^.#SE]/) {
        print "ERR\n";
        exit 0;
    }
    my @chars = split //, $line;
    for my $j (0 .. $C - 1) {
        my $ch = $chars[$j];
        if ($ch eq 'S') {
            $s_count++;
            $sr = $i; $sc = $j;
        } elsif ($ch eq 'E') {
            $e_count++;
            $er = $i; $ec = $j;
        }
    }
    push @grid, \@chars;
}

if ($s_count != 1 || $e_count != 1) {
    print "ERR\n";
    exit 0;
}

my @dist;
for my $i (0 .. $R - 1) {
    $dist[$i] = [ (-1) x $C ];
}

my @queue = ([$sr, $sc]);
$dist[$sr][$sc] = 0;
my $head = 0;

my @dr = (-1, 1, 0, 0);
my @dc = (0, 0, -1, 1);

while ($head < @queue) {
    my ($r, $c) = @{ $queue[$head++] };
    last if $r == $er && $c == $ec;
    for my $d (0 .. 3) {
        my $nr = $r + $dr[$d];
        my $nc = $c + $dc[$d];
        next if $nr < 0 || $nr >= $R || $nc < 0 || $nc >= $C;
        next if $dist[$nr][$nc] != -1;
        next if $grid[$nr][$nc] eq '#';
        $dist[$nr][$nc] = $dist[$r][$c] + 1;
        push @queue, [$nr, $nc];
    }
}

print $dist[$er][$ec], "\n";
exit 0;
