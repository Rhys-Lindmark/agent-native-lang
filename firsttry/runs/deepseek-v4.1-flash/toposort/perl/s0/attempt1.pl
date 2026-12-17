use strict;
use warnings;

my %deps;      # task -> hashref of deps
my %all;       # all task names

while (my $line = <STDIN>) {
    chomp $line;
    $line =~ s/\r$//;
    next if $line =~ /^\s*$/;
    if ($line =~ /^\s*([A-Za-z0-9_]+)\s*:\s*(.*)$/) {
        my $name = $1;
        my $rest = $2;
        $all{$name} = 1;
        $deps{$name} ||= {};
        for my $d (split /\s+/, $rest) {
            next if $d eq '';
            $all{$d} = 1;
            $deps{$name}{$d} = 1;
            $deps{$d} ||= {};
        }
    } else {
        # malformed? ignore
        next;
    }
}

# ensure every task has a deps hash
for my $t (keys %all) {
    $deps{$t} ||= {};
}

# Kahn's algorithm with lexicographic smallest ready task first
my %indeg;
for my $t (keys %all) {
    $indeg{$t} = 0;
}
for my $t (keys %deps) {
    for my $d (keys %{$deps{$t}}) {
        $indeg{$d} = 0 unless exists $indeg{$d};
        # edge t depends on d => d must come before t
        # indegree of t = number of deps
    }
}
for my $t (keys %all) {
    $indeg{$t} = scalar keys %{$deps{$t}};
}

my @ready = sort grep { $indeg{$_} == 0 } keys %all;
my @order;
my $count = 0;
my $total = scalar keys %all;

while (@ready) {
    my $cur = shift @ready;
    push @order, $cur;
    $count++;
    # find tasks that depend on $cur
    my @newly;
    for my $t (keys %all) {
        next unless exists $deps{$t}{$cur};
        delete $deps{$t}{$cur};
        $indeg{$t}--;
        if ($indeg{$t} == 0) {
            push @newly, $t;
        }
    }
    if (@newly) {
        @ready = sort (@ready, @newly);
    }
}

if ($count < $total) {
    print "CYCLE\n";
} else {
    print "$_\n" for @order;
}

exit 0;
