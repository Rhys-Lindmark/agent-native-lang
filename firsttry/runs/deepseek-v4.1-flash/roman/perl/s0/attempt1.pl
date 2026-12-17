#!/usr/bin/perl
use strict;
use warnings;

my @vals = (1000,900,500,400,100,90,50,40,10,9,5,4,1);
my @syms = qw(M CM D CD C XC L XL X IX V IV I);
my %sym2val;
for my $i (0..$#vals) { $sym2val{$syms[$i]} = $vals[$i]; }

sub to_roman {
    my ($n) = @_;
    return undef if $n < 1 || $n > 3999;
    my $r = '';
    for my $i (0..$#vals) {
        while ($n >= $vals[$i]) {
            $r .= $syms[$i];
            $n -= $vals[$i];
        }
    }
    return $r;
}

sub from_roman {
    my ($s) = @_;
    return undef unless defined $s && $s =~ /^[IVXLCDM]+$/;
    my $val = 0;
    my $prev = 0;
    for my $c (reverse split //, $s) {
        my $v = $sym2val{$c};
        if ($v < $prev) {
            $val -= $v;
        } else {
            $val += $v;
            $prev = $v;
        }
    }
    return undef if $val < 1 || $val > 3999;
    return undef unless (to_roman($val) // '') eq $s;
    return $val;
}

while (my $line = <STDIN>) {
    chomp $line;
    $line =~ s/^\s+|\s+$//g;
    next if $line eq '';
    my @t = split / /, $line;
    my $out = 'ERR';
    if (@t == 2 && $t[0] eq 'toroman') {
        if ($t[1] =~ /^[1-9][0-9]*$/ && $t[1] <= 3999) {
            my $r = to_roman($t[1]);
            $out = $r if defined $r;
        }
    } elsif (@t == 2 && $t[0] eq 'fromroman') {
        my $v = from_roman($t[1]);
        $out = $v if defined $v;
    } elsif (@t == 3 && $t[0] eq 'add') {
        my $a = from_roman($t[1]);
        my $b = from_roman($t[2]);
        if (defined $a && defined $b) {
            my $sum = $a + $b;
            my $r = to_roman($sum);
            $out = $r if defined $r;
        }
    }
    print "$out\n";
}

exit 0;
