#!/usr/bin/perl
use strict;
use warnings;

my $n;
while (my $line = <STDIN>) {
    chomp $line;
    next if $line =~ /^\s*$/;
    $n = $line + 0;
    last;
}
exit 0 unless defined $n;

my @parent = (0 .. $n);
my @size   = (1) x ($n + 1);
$size[0] = 0;
my $groups = $n;

sub find {
    my ($x) = @_;
    my $root = $x;
    $root = $parent[$root] while $parent[$root] != $root;
    while ($parent[$x] != $root) {
        my $next = $parent[$x];
        $parent[$x] = $root;
        $x = $next;
    }
    return $root;
}

sub valid {
    my ($v) = @_;
    return defined($v) && $v =~ /^-?\d+$/ && $v >= 1 && $v <= $n;
}

while (my $line = <STDIN>) {
    chomp $line;
    next if $line =~ /^\s*$/;
    my @tok = split / /, $line, -1;
    my $cmd = $tok[0];

    if ($cmd eq 'U') {
        my ($a, $b) = ($tok[1], $tok[2]);
        if (!valid($a) || !valid($b)) {
            print "ERR\n";
            next;
        }
        my $ra = find($a);
        my $rb = find($b);
        if ($ra != $rb) {
            if ($size[$ra] < $size[$rb]) {
                ($ra, $rb) = ($rb, $ra);
            }
            $parent[$rb] = $ra;
            $size[$ra] += $size[$rb];
            $groups--;
        }
    } elsif ($cmd eq 'Q') {
        my ($a, $b) = ($tok[1], $tok[2]);
        if (!valid($a) || !valid($b)) {
            print "ERR\n";
            next;
        }
        print((find($a) == find($b)) ? "YES\n" : "NO\n");
    } elsif ($cmd eq 'S') {
        my $a = $tok[1];
        if (!valid($a)) {
            print "ERR\n";
            next;
        }
        print $size[find($a)], "\n";
    } elsif ($cmd eq 'C') {
        print $groups, "\n";
    } else {
        print "ERR\n";
    }
}

exit 0;
