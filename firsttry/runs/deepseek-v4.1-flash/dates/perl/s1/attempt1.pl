#!/usr/bin/perl
use strict;
use warnings;

# Days in month for proleptic Gregorian
sub is_leap {
    my ($y) = @_;
    return ($y % 4 == 0 && ($y % 100 != 0 || $y % 400 == 0)) ? 1 : 0;
}

sub days_in_month {
    my ($y, $m) = @_;
    my @dm = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31);
    return 29 if $m == 2 && is_leap($y);
    return $dm[$m - 1];
}

sub valid_date {
    my ($y, $m, $d) = @_;
    return 0 if $y < 1 || $y > 9999;
    return 0 if $m < 1 || $m > 12;
    return 0 if $d < 1 || $d > days_in_month($y, $m);
    return 1;
}

# Convert date to days since 0001-01-01 (day 0 = 0001-01-01)
sub to_days {
    my ($y, $m, $d) = @_;
    my $days = 0;
    # days from years
    my $y1 = $y - 1;
    $days += $y1 * 365 + int($y1 / 4) - int($y1 / 100) + int($y1 / 400);
    # days from months in current year
    my @dm = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31);
    for my $i (1 .. $m - 1) {
        $days += ($i == 2 && is_leap($y)) ? 29 : $dm[$i - 1];
    }
    $days += $d - 1;
    return $days;
}

sub from_days {
    my ($days) = @_;
    return undef if $days < 0;
    # max days: 9999-12-31
    my $max = to_days(9999, 12, 31);
    return undef if $days > $max;
    # estimate year
    my $y = int($days / 365.2425) + 1;
    $y = 1 if $y < 1;
    $y = 9999 if $y > 9999;
    # adjust
    while (to_days($y, 1, 1) > $days) { $y--; }
    while (to_days($y + 1, 1, 1) <= $days && $y < 9999) { $y++; }
    my $rem = $days - to_days($y, 1, 1);
    my $m = 1;
    while ($m < 12 && $rem >= days_in_month($y, $m)) {
        $rem -= days_in_month($y, $m);
        $m++;
    }
    my $d = $rem + 1;
    return ($y, $m, $d);
}

sub fmt {
    my ($y, $m, $d) = @_;
    return sprintf("%04d-%02d-%02d", $y, $m, $d);
}

sub parse_date {
    my ($s) = @_;
    return undef unless defined $s && $s =~ /^(\d{4})-(\d{2})-(\d{2})$/;
    my ($y, $m, $d) = ($1, $2, $3);
    return undef unless valid_date($y, $m, $d);
    return ($y, $m, $d);
}

my @weekdays = ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday');

while (my $line = <STDIN>) {
    chomp $line;
    $line =~ s/\r$//;
    next if $line =~ /^\s*$/;
    my $out;
    if ($line =~ /^(\S+) \+ (\S+)$/) {
        my ($ds, $ns) = ($1, $2);
        my @d = parse_date($ds);
        if (!@d || $ns !~ /^-?\d+$/) { print "ERR\n"; next; }
        my $days = to_days(@d) + $ns;
        my @r = from_days($days);
        if (!@r) { print "ERR\n"; next; }
        print fmt(@r), "\n";
    } elsif ($line =~ /^(\S+) - (\S+)$/) {
        my ($d1s, $d2s) = ($1, $2);
        my @d1 = parse_date($d1s);
        my @d2 = parse_date($d2s);
        if (!@d1 || !@d2) { print "ERR\n"; next; }
        my $diff = to_days(@d1) - to_days(@d2);
        print "$diff\n";
    } elsif ($line =~ /^weekday (\S+)$/) {
        my @d = parse_date($1);
        if (!@d) { print "ERR\n"; next; }
        my $days = to_days(@d);
        # 0001-01-01 is a Monday (proleptic Gregorian)
        my $wd = $days % 7;
        print $weekdays[$wd], "\n";
    } else {
        print "ERR\n";
    }
}

exit 0;
