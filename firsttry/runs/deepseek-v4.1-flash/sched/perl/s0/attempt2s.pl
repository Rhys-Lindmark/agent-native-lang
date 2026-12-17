#!/usr/bin/perl
use strict;
use warnings;

my %prio;
my %seq;
my $counter = 0;
my $heap = [];

sub cmp {
    my ($a, $b) = @_;
    return $b->[0] <=> $a->[0] || $a->[1] <=> $b->[1];
}

sub heap_push {
    my ($h, $item) = @_;
    push @$h, $item;
    my $i = $#$h;
    while ($i > 0) {
        my $p = int(($i - 1) / 2);
        if (cmp($h->[$i], $h->[$p]) < 0) {
            @$h[$i, $p] = @$h[$p, $i];
            $i = $p;
        } else {
            last;
        }
    }
}

sub heap_pop {
    my ($h) = @_;
    return undef unless @$h;
    my $top = $h->[0];
    my $last = pop @$h;
    if (@$h) {
        $h->[0] = $last;
        my $i = 0;
        my $n = scalar @$h;
        while (1) {
            my $l = 2 * $i + 1;
            my $r = 2 * $i + 2;
            my $min = $i;
            if ($l < $n && cmp($h->[$l], $h->[$min]) < 0) { $min = $l; }
            if ($r < $n && cmp($h->[$r], $h->[$min]) < 0) { $min = $r; }
            if ($min != $i) {
                @$h[$i, $min] = @$h[$min, $i];
                $i = $min;
            } else {
                last;
            }
        }
    }
    return $top;
}

sub heap_clean {
    my ($h) = @_;
    while (@$h) {
        my $top = $h->[0];
        my $name = $top->[2];
        if (exists $prio{$name} && $prio{$name} == -$top->[0] && $seq{$name} == $top->[1]) {
            last;
        }
        heap_pop($h);
    }
}

my @lines = <STDIN>;
for my $line (@lines) {
    chomp $line;
    next if $line eq '';
    my @tok = split / /, $line;
    my $cmd = $tok[0];
    if ($cmd eq 'ADD') {
        my ($name, $p) = ($tok[1], $tok[2] + 0);
        if (exists $prio{$name}) {
            print "ERR\n";
        } else {
            $prio{$name} = $p;
            $seq{$name} = $counter++;
            heap_push($heap, [-$p, $seq{$name}, $name]);
            print "OK\n";
        }
    } elsif ($cmd eq 'RUN') {
        heap_clean($heap);
        if (@$heap) {
            my $top = heap_pop($heap);
            my $name = $top->[2];
            delete $prio{$name};
            delete $seq{$name};
            print "$name\n";
        } else {
            print "IDLE\n";
        }
    } elsif ($cmd eq 'PEEK') {
        heap_clean($heap);
        if (@$heap) {
            print $heap->[0][2], "\n";
        } else {
            print "IDLE\n";
        }
    } elsif ($cmd eq 'BOOST') {
        my ($name, $d) = ($tok[1], $tok[2] + 0);
        if (exists $prio{$name}) {
            $prio{$name} += $d;
            $seq{$name} = $counter++;
            heap_push($heap, [-$prio{$name}, $seq{$name}, $name]);
            print "OK\n";
        } else {
            print "ERR\n";
        }
    } elsif ($cmd eq 'COUNT') {
        print scalar(keys %prio), "\n";
    }
}

exit 0;
