#!/usr/bin/perl
use strict;
use warnings;

my $capacity = <STDIN>;
chomp $capacity;
$capacity = 0 unless defined $capacity && $capacity =~ /^\d+$/;

my %cache;
my $head = undef;
my $tail = undef;

my %prev;
my %next;

sub unlink_node {
    my ($k) = @_;
    my $p = $prev{$k};
    my $n = $next{$k};
    if (defined $p) { $next{$p} = $n; } else { $head = $n; }
    if (defined $n) { $prev{$n} = $p; } else { $tail = $p; }
    delete $prev{$k};
    delete $next{$k};
}

sub push_front {
    my ($k) = @_;
    $prev{$k} = undef;
    $next{$k} = $head;
    if (defined $head) { $prev{$head} = $k; }
    $head = $k;
    $tail = $k unless defined $tail;
}

sub move_to_front {
    my ($k) = @_;
    return if $head == $k || (!defined $head);
    if ($head == $k) { return; }
    unlink_node($k);
    push_front($k);
}

while (my $line = <STDIN>) {
    chomp $line;
    next if $line =~ /^\s*$/;
    my @parts = split /\s+/, $line;
    my $cmd = $parts[0];
    if ($cmd eq 'GET') {
        my $k = $parts[1];
        if (exists $cache{$k}) {
            print $cache{$k}, "\n";
            move_to_front($k);
        } else {
            print "-1\n";
        }
    } elsif ($cmd eq 'PUT') {
        my $k = $parts[1];
        my $v = $parts[2];
        if ($capacity == 0) {
            next;
        }
        if (exists $cache{$k}) {
            $cache{$k} = $v;
            move_to_front($k);
        } else {
            $cache{$k} = $v;
            push_front($k);
            if (scalar(keys %cache) > $capacity) {
                my $evict = $tail;
                unlink_node($evict);
                delete $cache{$evict};
            }
        }
    }
}

exit 0;
