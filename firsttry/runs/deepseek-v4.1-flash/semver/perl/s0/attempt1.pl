use strict;
use warnings;

my @valid;
my $invalid = 0;

while (my $line = <STDIN>) {
    chomp $line;
    next if $line eq '';

    my $orig = $line;

    # Parse: MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
    if ($line =~ /^([0-9]+)\.([0-9]+)\.([0-9]+)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$/) {
        my ($maj, $min, $pat, $pre, $build) = ($1, $2, $3, $4, $5);
        my $ok = 1;

        # No leading zeros for numbers (unless "0")
        for my $n ($maj, $min, $pat) {
            if (length($n) > 1 && substr($n, 0, 1) eq '0') { $ok = 0; last; }
            if (length($n) > 30) { $ok = 0; last; }
        }

        # Validate prerelease
        my @pre_ids;
        if (defined $pre && $ok) {
            my @ids = split /\./, $pre, -1;
            for my $id (@ids) {
                if ($id eq '' || $id !~ /^[0-9A-Za-z-]+$/) { $ok = 0; last; }
                if ($id =~ /^[0-9]+$/ && length($id) > 1 && substr($id,0,1) eq '0') { $ok = 0; last; }
            }
            @pre_ids = @ids if $ok;
        }

        # Validate build
        if (defined $build && $ok) {
            my @ids = split /\./, $build, -1;
            for my $id (@ids) {
                if ($id eq '' || $id !~ /^[0-9A-Za-z-]+$/) { $ok = 0; last; }
            }
        }

        if ($ok) {
            push @valid, {
                orig => $orig,
                maj => $maj, min => $min, pat => $pat,
                pre => (defined $pre ? [@pre_ids] : undef),
                order => scalar(@valid),
            };
        } else {
            $invalid++;
        }
    } else {
        $invalid++;
    }
}

sub cmp_num_str {
    my ($a, $b) = @_;
    if (length($a) != length($b)) {
        return length($a) <=> length($b);
    }
    return $a cmp $b;
}

sub cmp_pre {
    my ($a, $b) = @_;
    # undef means no prerelease -> higher
    if (!defined $a && !defined $b) { return 0; }
    if (!defined $a) { return 1; }
    if (!defined $b) { return -1; }
    my $n = @$a < @$b ? @$a : @$b;
    for my $i (0..$n-1) {
        my ($x, $y) = ($a->[$i], $b->[$i]);
        my $xn = ($x =~ /^[0-9]+$/);
        my $yn = ($y =~ /^[0-9]+$/);
        if ($xn && $yn) {
            my $c = cmp_num_str($x, $y);
            return $c if $c != 0;
        } elsif ($xn) {
            return -1;
        } elsif ($yn) {
            return 1;
        } else {
            my $c = $x cmp $y;
            return $c if $c != 0;
        }
    }
    return @$a <=> @$b;
}

@valid = sort {
    my $c = cmp_num_str($a->{maj}, $b->{maj});
    return $c if $c != 0;
    $c = cmp_num_str($a->{min}, $b->{min});
    return $c if $c != 0;
    $c = cmp_num_str($a->{pat}, $b->{pat});
    return $c if $c != 0;
    $c = cmp_pre($a->{pre}, $b->{pre});
    return $c if $c != 0;
    return $a->{order} <=> $b->{order};
} @valid;

for my $v (@valid) {
    print $v->{orig}, "\n";
}
print "invalid $invalid\n";

exit 0;
