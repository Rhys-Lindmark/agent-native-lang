#!/usr/bin/perl
use strict;
use warnings;
use Math::BigInt;

my $sum = Math::BigInt->new(0);
my $prefix = Math::BigInt->new(0);
my $max_prefix = Math::BigInt->new(0);

while (my $line = <STDIN>) {
    chomp $line;
    $line =~ s/^\s+|\s+$//g;
    next if $line eq '';
    unless ($line =~ /^[+-]?\d+$/) {
        print "ERR\n";
        print "ERR\n";
        exit 0;
    }
    my $x = Math::BigInt->new($line);
    $sum->badd($x);
    $prefix->badd($x);
    if ($prefix->bcmp($max_prefix) > 0) {
        $max_prefix = $prefix->copy();
    }
}

print $sum->bstr(), "\n";
print $max_prefix->bstr(), "\n";

exit 0;
