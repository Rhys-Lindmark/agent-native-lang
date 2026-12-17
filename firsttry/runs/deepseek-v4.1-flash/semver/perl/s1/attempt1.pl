use strict;
use warnings;

my @valid;
my $invalid = 0;

while (my $line = <STDIN>) {
    chomp $line;
    next if $line eq '';
    my $parsed = parse_version($line);
    if ($parsed) {
        push @valid, { raw => $line, parsed => $parsed };
    } else {
        $invalid++;
    }
}

@valid = sort { compare_versions($a->{parsed}, $b->{parsed}) } @valid;

for my $v (@valid) {
    print $v->{raw}, "\n";
}
print "invalid $invalid\n";

sub parse_version {
    my ($s) = @_;
    if ($s =~ /\A(0|[1-9][0-9]{0,29})\.(0|[1-9][0-9]{0,29})\.(0|[1-9][0-9]{0,29})(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?\z/) {
        my ($major, $minor, $patch, $pre, $build) = ($1, $2, $3, $4, $5);
        my @pre_ids;
        if (defined $pre) {
            @pre_ids = split /\./, $pre, -1;
            for my $id (@pre_ids) {
                return undef if $id eq '';
                if ($id =~ /\A[0-9]+\z/) {
                    return undef if length($id) > 1 && substr($id, 0, 1) eq '0';
                }
            }
        }
        my @build_ids;
        if (defined $build) {
            @build_ids = split /\./, $build, -1;
            for my $id (@build_ids) {
                return undef if $id eq '';
            }
        }
        return {
            major => $major,
            minor => $minor,
            patch => $patch,
            has_pre => (defined $pre ? 1 : 0),
            pre => \@pre_ids,
        };
    }
    return undef;
}

sub compare_versions {
    my ($a, $b) = @_;
    my $c = cmp_num($a->{major}, $b->{major});
    return $c if $c;
    $c = cmp_num($a->{minor}, $b->{minor});
    return $c if $c;
    $c = cmp_num($a->{patch}, $b->{patch});
    return $c if $c;

    if ($a->{has_pre} && !$b->{has_pre}) { return -1; }
    if (!$a->{has_pre} && $b->{has_pre}) { return 1; }
    if (!$a->{has_pre} && !$b->{has_pre}) { return 0; }

    my @pa = @{$a->{pre}};
    my @pb = @{$b->{pre}};
    my $n = @pa < @pb ? @pa : @pb;
    for my $i (0 .. $n - 1) {
        my $c2 = cmp_ident($pa[$i], $pb[$i]);
        return $c2 if $c2;
    }
    return @pa <=> @pb;
}

sub cmp_num {
    my ($x, $y) = @_;
    if (length($x) != length($y)) {
        return length($x) <=> length($y);
    }
    return $x cmp $y;
}

sub cmp_ident {
    my ($x, $y) = @_;
    my $xn = ($x =~ /\A[0-9]+\z/) ? 1 : 0;
    my $yn = ($y =~ /\A[0-9]+\z/) ? 1 : 0;
    if ($xn && $yn) {
        return cmp_num($x, $y);
    }
    if ($xn && !$yn) { return -1; }
    if (!$xn && $yn) { return 1; }
    return $x cmp $y;
}
