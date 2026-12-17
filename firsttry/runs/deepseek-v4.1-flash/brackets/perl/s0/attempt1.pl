#!/usr/bin/perl
use strict;
use warnings;

my %match = (')' => '(', ']' => '[', '}' => '{', '>' => '<');

while (my $line = <STDIN>) {
    chomp $line;
    next if $line eq '';

    my @stack;              # each element: [opener_char, column]
    my $depth = 0;
    my $max_depth = 0;
    my $err_col;

    my $len = length $line;
    for my $i (0 .. $len - 1) {
        my $ch = substr($line, $i, 1);
        my $col = $i + 1;

        if ($ch eq '(' || $ch eq '[' || $ch eq '{' || $ch eq '<') {
            push @stack, [$ch, $col];
            $depth++;
            $max_depth = $depth if $depth > $max_depth;
        }
        elsif ($ch eq ')' || $ch eq ']' || $ch eq '}' || $ch eq '>') {
            if (!@stack || $stack[-1][0] ne $match{$ch}) {
                $err_col = $col;
                last;
            }
            pop @stack;
            $depth--;
        }
    }

    if (defined $err_col) {
        print "ERR $err_col\n";
    }
    elsif (@stack) {
        print "ERR $stack[-1][1]\n";
    }
    else {
        print "OK $max_depth\n";
    }
}

exit 0;
