use strict;
use warnings;

my %deps;
my %nodes;

while (my $line = <STDIN>) {
    chomp $line;
    next if $line =~ /^\s*$/;
    my ($name, $rest) = split /\s*:\s*/, $line, 2;
    next unless defined $name;
    $name =~ s/^\s+|\s+$//g;
    next if $name eq '';
    $nodes{$name} = 1;
    $deps{$name} ||= {};
    if (defined $rest) {
        for my $d (split /\s+/, $rest) {
            next if $d eq '';
            $nodes{$d} = 1;
            $deps{$name}{$d} = 1;
        }
    }
}

# Compute indegree: number of dependencies not yet resolved
my %indeg;
for my $n (keys %nodes) {
    $indeg{$n} = scalar keys %{ $deps{$n} || {} };
}

# Reverse adjacency: dep -> dependents
my %rdeps;
for my $n (keys %nodes) {
    for my $d (keys %{ $deps{$n} || {} }) {
        push @{ $rdeps{$d} }, $n;
    }
}

my @ready = grep { $indeg{$_} == 0 } keys %nodes;
my @result;

while (@ready) {
    # pick lexicographically smallest
    my $min_idx = 0;
    for my $i (1 .. $#ready) {
        if ($ready[$i] lt $ready[$min_idx]) {
            $min_idx = $i;
        }
    }
    my $cur = splice(@ready, $min_idx, 1);
    push @result, $cur;
    for my $dep (@{ $rdeps{$cur} || [] }) {
        $indeg{$dep}--;
        if ($indeg{$dep} == 0) {
            push @ready, $dep;
        }
    }
}

if (@result != scalar keys %nodes) {
    print "CYCLE\n";
} else {
    print "$_\n" for @result;
}

exit 0;
