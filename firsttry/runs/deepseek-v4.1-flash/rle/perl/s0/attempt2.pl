use strict;
use warnings;

while (my $line = <STDIN>) {
    chomp $line;
    next if $line eq '';

    my ($cmd, $arg) = split / /, $line, 2;
    $arg = '' unless defined $arg;

    if ($cmd eq 'E') {
        my $out = '';
        while ($arg =~ /(.)\1*/g) {
            my $run = $&;
            $out .= length($run) . substr($run, 0, 1);
        }
        print "$out\n";
    } elsif ($cmd eq 'D') {
        my $pos = 0;
        my $out = '';
        my $len = length $arg;
        my $ok = 1;
        while ($pos < $len) {
            if ($arg =~ /\G([1-9][0-9]*)([A-Za-z])/gc) {
                my ($count, $ch) = ($1, $2);
                $out .= $ch x $count;
                $pos = pos($arg);
            } else {
                $ok = 0;
                last;
            }
        }
        print $ok ? "$out\n" : "ERR\n";
    } else {
        print "ERR\n";
    }
}

exit 0;
