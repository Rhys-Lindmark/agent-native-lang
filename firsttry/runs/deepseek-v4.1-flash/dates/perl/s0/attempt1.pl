use strict;
use warnings;

sub is_leap {
    my ($y) = @_;
    return ($y % 4 == 0 && $y % 100 != 0) || ($y % 400 == 0);
}

sub days_in_month {
    my ($y, $m) = @_;
    my @d = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31);
    return 29 if $m == 2 && is_leap($y);
    return $d[$m - 1];
}

sub valid_date {
    my ($y, $m, $d) = @_;
    return 0 if $y < 1 || $y > 9999;
    return 0 if $m < 1 || $m > 12;
    return 0 if $d < 1 || $d > days_in_month($y, $m);
    return 1;
}

# Days from 0001-01-01 (day 0)
sub to_days {
    my ($y, $m, $d) = @_;
    my $days = 0;
    # days in years before y
    my $py = $y - 1;
    $days += $py * 365 + int($py / 4) - int($py / 100) + int($py / 400);
    for my $mm (1 .. $m - 1) {
        $days += days_in_month($y, $mm);
    }
    $days += $d - 1;
    return $days;
}

sub from_days {
    my ($days) = @_;
    # find year
    my $y = 1;
    # estimate
    my $py = int($days / 365.2425);
    $y = $py + 1;
    $y = 1 if $y < 1;
    # adjust
    while (to_days($y, 1, 1) > $days) { $y--; }
    while (to_days($y + 1, 1, 1) <= $days) { $y++; }
    my $rem = $days - to_days($y, 1, 1);
    my $m = 1;
    while ($rem >= days_in_month($y, $m)) {
        $rem -= days_in_month($y, $m);
        $m++;
    }
    my $d = $rem + 1;
    return ($y, $m, $d);
}

sub parse_date {
    my ($s) = @_;
    return undef unless defined $s && $s =~ /^(\d{4})-(\d{2})-(\d{2})$/;
    my ($y, $m, $d) = ($1, $2, $3);
    return undef unless valid_date($y, $m, $d);
    return ($y, $m, $d);
}

sub fmt {
    my ($y, $m, $d) = @_;
    return sprintf("%04d-%02d-%02d", $y, $m, $d);
}

sub in_range {
    my ($days) = @_;
    return $days >= 0 && $days <= to_days(9999, 12, 31);
}

my @weekdays = qw(Monday Tuesday Wednesday Thursday Friday Saturday Sunday);

while (my $line = <STDIN>) {
    chomp $line;
    $line =~ s/^\s+|\s+$//g;
    next if $line eq '';
    my @parts = split / /, $line;
    my $ok = 0;
    my $out;

    if (@parts == 3 && $parts[1] eq '+') {
        my @d = parse_date($parts[0]);
        if (@d && $parts[2] =~ /^-?\d+$/) {
            my $base = to_days(@d);
            my $res = $base + $parts[2];
            if (in_range($res)) {
                $out = fmt(from_days($res));
                $ok = 1;
            }
        }
    } elsif (@parts == 3 && $parts[1] eq '-') {
        my @d1 = parse_date($parts[0]);
        my @d2 = parse_date($parts[2]);
        if (@d1 && @d2) {
            $out = to_days(@d1) - to_days(@d2);
            $ok = 1;
        }
    } elsif (@parts == 2 && $parts[0] eq 'weekday') {
        my @d = parse_date($parts[1]);
        if (@d) {
            my $days = to_days(@d);
            $out = $weekdays[$days % 7];
            $ok = 1;
        }
    }

    print $ok ? "$out\n" : "ERR\n";
}

exit 0;
