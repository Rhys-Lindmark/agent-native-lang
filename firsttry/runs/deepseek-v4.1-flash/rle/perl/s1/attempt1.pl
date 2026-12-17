#!/usr/bin/perl
use strict;
use warnings;

while (my $line = <STDIN>) {
    chomp $line;
    next if $line eq '';
    my ($cmd, $s) = split(/ /, $line, 2);
    $s = '' unless defined $s;

    if ($cmd eq 'E') {
        my $out = '';
        while ($s =~ /(.)\1*/g) {
            my $run = $&;
            $out .= length($run) . substr($run, 0, 1);
        }
        print "$out\n";
    } elsif ($cmd eq 'D') {
        my $out = '';
        my $valid = 1;
        pos($s) = 0;
        while (pos($s) < length($s)) {
            if ($s =~ /\G([1-9][0-9]*)([A-Za-z])/gc) {
                $out .= $2 x $1;
            } else {
                $valid = 0;
                last;
            }
        }
        print $valid ? "$out\n" : "ERR\n";
    }
}
exit 0;
