#!/usr/bin/perl
use strict;
use warnings;

# Priority queue implemented as a binary max-heap.
# Each element: [priority, seq, name]
# Ordering: higher priority first; for equal priority, smaller seq first
# (earlier eligible). BOOST makes a task count as "now", i.e. it gets a
# sequence number larger than any currently waiting task, but for ties it
# should come AFTER every task already waiting. So for equal priority, we
# want the SMALLEST seq first. A freshly ADDed task gets the smallest
# available seq among waiting? No -- ADD inserts with a new seq; ties among
# equal priorities go to earliest eligible. BOOST sets seq to a value larger
# than all current seqs (so it loses ties). ADD gives the next seq number.

my @heap;        # array of [prio, seq, name]
my %pos;         # name -> index in heap (for BOOST decrease/increase)
my %waiting;     # name -> [prio, seq] to detect duplicates
my $next_seq = 0;

sub better {
    my ($a, $b) = @_;
    # returns true if $a should be above $b in max-heap
    if ($a->[0] != $b->[0]) { return $a->[0] > $b->[0]; }
    return $a->[1] < $b->[1];
}

sub swap {
    my ($i, $j) = @_;
    my $tmp = $heap[$i];
    $heap[$i] = $heap[$j];
    $heap[$j] = $tmp;
    $pos{$heap[$i][2]} = $i;
    $pos{$heap[$j][2]} = $j;
}

sub sift_up {
    my ($i) = @_;
    while ($i > 0) {
        my $parent = int(($i - 1) / 2);
        if (better($heap[$i], $heap[$parent])) {
            swap($i, $parent);
            $i = $parent;
        } else {
            break;
        }
    }
}

sub sift_down {
    my ($i) = @_;
    my $n = scalar @heap;
    while (1) {
        my $l = 2 * $i + 1;
        my $r = 2 * $i + 2;
        my $best = $i;
        if ($l < $n && better($heap[$l], $heap[$best])) { $best = $l; }
        if ($r < $n && better($heap[$r], $heap[$best])) { $best = $r; }
        if ($best == $i) { break; }
        swap($i, $best);
        $i = $best;
    }
}

sub push_task {
    my ($prio, $seq, $name) = @_;
    push @heap, [$prio, $seq, $name];
    my $i = scalar @heap - 1;
    $pos{$name} = $i;
    sift_up($i);
}

sub pop_top {
    my $n = scalar @heap;
    my $top = $heap[0];
    my $last = $heap[$n - 1];
    pop @heap;
    delete $pos{$top->[2]};
    if ($n - 1 > 0) {
        $heap[0] = $last;
        $pos{$last->[2]} = 0;
        sift_down(0);
    }
    return $top;
}

sub peek_top {
    return $heap[0];
}

# Read all of stdin
my @lines = <STDIN>;
my @out;

for my $line (@lines) {
    $line =~ s/\r?\n$//;
    next if $line eq '';
    my @tok = split / /, $line;
    my $cmd = $tok[0];
    if ($cmd eq 'ADD') {
        my $name = $tok[1];
        my $p = $tok[2] + 0;
        if (exists $waiting{$name}) {
            push @out, 'ERR';
        } else {
            my $seq = $next_seq++;
            $waiting{$name} = [$p, $seq];
            push_task($p, $seq, $name);
            push @out, 'OK';
        }
    } elsif ($cmd eq 'RUN') {
        if (!@heap) {
            push @out, 'IDLE';
        } else {
            my $top = pop_top();
            delete $waiting{$top->[2]};
            push @out, $top->[2];
        }
    } elsif ($cmd eq 'PEEK') {
        if (!@heap) {
            push @out, 'IDLE';
        } else {
            push @out, $heap[0][2];
        }
    } elsif ($cmd eq 'BOOST') {
        my $name = $tok[1];
        my $d = $tok[2] + 0;
        if (!exists $waiting{$name}) {
            push @out, 'ERR';
        } else {
            my $i = $pos{$name};
            $heap[$i][0] += $d;
            $waiting{$name}[0] = $heap[$i][0];
            # Boost makes it eligible "now": assign seq larger than all.
            my $newseq = $next_seq++;
            $heap[$i][1] = $newseq;
            $waiting{$name}[1] = $newseq;
            # Priority increased -> sift up; decreased -> sift down.
            if ($d >= 0) {
                sift_up($i);
            } else {
                sift_down($i);
            }
            push @out, 'OK';
        }
    } elsif ($cmd eq 'COUNT') {
        push @out, scalar(@heap);
    }
}

print join("\n", @out);
if (@out) { print "\n"; }
exit 0;
