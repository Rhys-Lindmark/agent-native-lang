use strict;
use warnings;

my %bal;
my @out;

while (my $line = <STDIN>) {
    chomp $line;
    $line =~ s/^\s+|\s+$//g;
    next if $line eq '';
    my @p = split /\s+/, $line;
    my $cmd = $p[0];

    if ($cmd eq 'OPEN') {
        my $name = $p[1];
        if (exists $bal{$name}) {
            push @out, 'ERR exists';
        } else {
            $bal{$name} = 0;
            push @out, 'OK';
        }
    } elsif ($cmd eq 'DEPOSIT') {
        my ($name, $amt) = @p[1,2];
        if (!exists $bal{$name}) {
            push @out, 'ERR unknown';
        } elsif ($amt !~ /^\d+$/ || $amt <= 0) {
            push @out, 'ERR amount';
        } else {
            $bal{$name} += $amt;
            push @out, 'OK';
        }
    } elsif ($cmd eq 'WITHDRAW') {
        my ($name, $amt) = @p[1,2];
        if (!exists $bal{$name}) {
            push @out, 'ERR unknown';
        } elsif ($amt !~ /^\d+$/ || $amt <= 0) {
            push @out, 'ERR amount';
        } elsif ($amt > $bal{$name}) {
            push @out, 'ERR insufficient';
        } else {
            $bal{$name} -= $amt;
            push @out, 'OK';
        }
    } elsif ($cmd eq 'TRANSFER') {
        my ($from, $to, $amt) = @p[1,2,3];
        if (!exists $bal{$from} || !exists $bal{$to}) {
            push @out, 'ERR unknown';
        } elsif ($from eq $to) {
            push @out, 'ERR self';
        } elsif ($amt !~ /^\d+$/ || $amt <= 0) {
            push @out, 'ERR amount';
        } elsif ($amt > $bal{$from}) {
            push @out, 'ERR insufficient';
        } else {
            $bal{$from} -= $amt;
            $bal{$to} += $amt;
            push @out, 'OK';
        }
    } elsif ($cmd eq 'BALANCE') {
        my $name = $p[1];
        if (!exists $bal{$name}) {
            push @out, 'ERR unknown';
        } else {
            push @out, $bal{$name};
        }
    }
}

my $total = 0;
$total += $_ for values %bal;
push @out, "TOTAL $total";

print "$_\n" for @out;
exit 0;
