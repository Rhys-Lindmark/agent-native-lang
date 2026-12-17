#!/usr/bin/perl
use strict;
use warnings;

my %close_of = (')' => '(', ']' => '[', '}' => '{', '>' => '<');
my %is_open = ('(' => 1, '[' => 1, '{' => 1, '<' => 1);

while (defined(my $line = <STDIN>)) {
    chomp $line;
    $line =~ s/\r$//;
    next if $line eq '';

    my @stack;        # openers: [char, column]
    my $maxdepth = 0;
    my $err = 0;
    my $len = length $line;

    for (my $i = 0; $i < $len; $i++) {
        my $ch = substr($line, $i, 1);
        my $col = $i + 1;
        if ($is_open{$ch}) {
            push @stack, [$ch, $col];
            $maxdepth = scalar(@stack) if scalar(@stack) > $maxdepth;
        } elsif (exists $close_of{$ch}) {
            if (!@stack || $stack[-1][0] ne $close_of{$ch}) {
                $err = $col;
                last;
            }
            pop @stack;
        }
    }

    if ($err) {
        print "ERR $err\n";
    } elsif (@stack) {
        print "ERR $stack[-1][1]\n";
    } else {
        print "OK $maxdepth\n";
    }
}

exit 0;
