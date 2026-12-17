use strict;
use warnings;

my $data = do { local $/; <STDIN> };
my @lines = split /\n/, $data;

my $n = 0;
my $idx = 0;

# Find first non-empty line for N
while ($idx < @lines) {
    my $line = $lines[$idx++];
    $line =~ s/\r$//;
    next if $line =~ /^\s*$/;
    if ($line =~ /^\s*(\d+)\s*$/) {
        $n = $1;
    }
    last;
}

my @parent = (0 .. $n);
my @size = (1) x ($n + 1);
$size[0] = 0;
my $groups = $n;

sub find {
    my ($x) = @_;
    while ($parent[$x] != $x) {
        $parent[$x] = $parent[$parent[$x]];
        $x = $parent[$x];
    }
    return $x;
}

sub valid {
    my ($x) = @_;
    return defined($x) && $x =~ /^-?\d+$/ && $x >= 1 && $x <= $n;
}

while ($idx < @lines) {
    my $line = $lines[$idx++];
    $line =~ s/\r$//;
    next if $line =~ /^\s*$/;
    my @tok = split / /, $line;
    next unless @tok;
    my $cmd = $tok[0];

    if ($cmd eq 'U') {
        if (@tok != 3 || !valid($tok[1]) || !valid($tok[2])) {
            print "ERR\n";
            next;
        }
        my $a = $tok[1] + 0;
        my $b = $tok[2] + 0;
        my $ra = find($a);
        my $rb = find($b);
        if ($ra != $rb) {
            if ($size[$ra] < $size[$rb]) {
                ($ra, $rb) = ($rb, $ra);
            }
            $parent[$rb] = $ra;
            $size[$ra] += $size[$rb];
            $groups--;
        }
    } elsif ($cmd eq 'Q') {
        if (@tok != 3 || !valid($tok[1]) || !valid($tok[2])) {
            print "ERR\n";
            next;
        }
        my $a = $tok[1] + 0;
        my $b = $tok[2] + 0;
        if (find($a) == find($b)) {
            print "YES\n";
        } else {
            print "NO\n";
        }
    } elsif ($cmd eq 'S') {
        if (@tok != 2 || !valid($tok[1])) {
            print "ERR\n";
            next;
        }
        my $a = $tok[1] + 0;
        print $size[find($a)], "\n";
    } elsif ($cmd eq 'C') {
        if (@tok != 1) {
            print "ERR\n";
            next;
        }
        print $groups, "\n";
    } else {
        print "ERR\n";
    }
}

exit 0;
