#!/usr/bin/perl
use strict;
use warnings;

my $first = <STDIN>;
if (!defined $first) {
    print "ERR\n";
    exit 0;
}
$first =~ s/\r?\n\z//;
if ($first !~ /\A[1-9][0-9]*\z/ || length($first) > 3) {
    print "ERR\n";
    exit 0;
}
my $W = int($first);
if ($W < 1 || $W > 200) {
    print "ERR\n";
    exit 0;
}

my @lines = <STDIN>;
my @paras;
my @cur;

sub flush_para {
    if (@cur) {
        push @paras, [@cur];
        @cur = ();
    }
}

for my $line (@lines) {
    $line =~ s/\r?\n\z//;
    my @words = ($line =~ /([^ \n]+)/g);
    if (@words) {
        push @cur, @words;
    } else {
        flush_para();
    }
}
flush_para();

my @out;
my $first_para = 1;
for my $para (@paras) {
    push @out, "" unless $first_para;
    $first_para = 0;

    my @buf;
    my $curlen = 0;

    for my $word (@$para) {
        my $wlen = length($word);
        if ($wlen > $W) {
            if ($curlen > 0) {
                push @buf, join(" ", @{$buf[-1]});
                $curlen = 0;
            }
            my $rest = $word;
            while (length($rest) > $W) {
                push @out, substr($rest, 0, $W);
                $rest = substr($rest, $W);
            }
            if (length($rest) > 0) {
                # start new line with remainder
                push @buf, [$rest];
                $curlen = length($rest);
            }
        } else {
            if ($curlen == 0) {
                push @buf, [$word];
                $curlen = $wlen;
            } elsif ($curlen + 1 + $wlen <= $W) {
                push @{$buf[-1]}, $word;
                $curlen += 1 + $wlen;
            } else {
                push @out, join(" ", @{$buf[-1]});
                push @buf, [$word];
                $curlen = $wlen;
            }
        }
    }
    if (@buf) {
        push @out, join(" ", @{$buf[-1]});
    }
}

print join("\n", @out), "\n" if @out;
exit 0;
