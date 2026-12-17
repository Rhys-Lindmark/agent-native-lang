use strict;
use warnings;

my %bal;
my @out;

while (my $line = <STDIN>) {
    chomp $line;
    next if $line =~ /^\s*$/;
    my @t = split ' ', $line;
    my $cmd = shift @t;

    if ($cmd eq 'OPEN') {
        my ($name) = @t;
        if (exists $bal{$name}) {
            push @out, 'ERR exists';
        } else {
            $bal{$name} = 0;
            push @out, 'OK';
        }
    }
    elsif ($cmd eq 'DEPOSIT') {
        my ($name, $amt) = @t;
        if (!exists $bal{$name}) {
            push @out, 'ERR unknown';
        }
        elsif (!defined $amt || $amt !~ /^-?\d+$/ || $amt <= 0) {
            push @out, 'ERR amount';
        } else {
            $bal{$name} += $amt;
            push @out, 'OK';
        }
    }
    elsif ($cmd eq 'WITHDRAW') {
        my ($name, $amt) = @t;
        if (!exists $bal{$name}) {
            push @out, 'ERR unknown';
        }
        elsif (!defined $amt || $amt !~ /^-?\d+$/ || $amt <= 0) {
            push @out, 'ERR amount';
        }
        elsif ($bal{$name} < $amt) {
            push @out, 'ERR insufficient';
        } else {
            $bal{$name} -= $amt;
            push @out, 'OK';
        }
    }
    elsif ($cmd eq 'TRANSFER') {
        my ($from, $to, $amt) = @t;
        if (!exists $bal{$from} || !exists $bal{$to}) {
            push @out, 'ERR unknown';
        }
        elsif ($from eq $to) {
            push @out, 'ERR self';
        }
        elsif (!defined $amt || $amt !~ /^-?\d+$/ || $amt <= 0) {
            push @out, 'ERR amount';
        }
        elsif ($bal{$from} < $amt) {
            push @out, 'ERR insufficient';
        } else {
            $bal{$from} -= $amt;
            $bal{$to} += $amt;
            push @out, 'OK';
        }
    }
    elsif ($cmd eq 'BALANCE') {
        my ($name) = @t;
        if (!exists $bal{$name}) {
            push @out, 'ERR unknown';
        } else {
            push @out, $bal{$name};
        }
    }
    else {
        push @out, 'ERR unknown';
    }
}

my $total = 0;
$total += $_ for values %bal;
push @out, "TOTAL $total";

print "$_\n" for @out;
exit 0;
