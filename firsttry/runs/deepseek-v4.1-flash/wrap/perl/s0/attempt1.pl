use strict;
use warnings;

my $first = <STDIN>;
if (!defined $first) {
    print "ERR\n";
    exit 0;
}
chomp $first;
$first =~ s/\r\z//;

if ($first !~ /\A(?:[1-9][0-9]*|0)\z/ || length($first) > 3) {
    print "ERR\n";
    exit 0;
}
my $W = $first + 0;
if ($W < 1 || $W > 200) {
    print "ERR\n";
    exit 0;
}

my @lines = <STDIN>;
my @paras;
my @cur;
for my $line (@lines) {
    $line =~ s/\r?\n\z//;
    if ($line =~ /^\s*$/) {
        if (@cur) {
            push @paras, [@cur];
            @cur = ();
        }
    } else {
        push @cur, $line;
    }
}
push @paras, [@cur] if @cur;

my @out_paras;
for my $para (@paras) {
    my @words;
    for my $line (@$para) {
        push @words, grep { length } split / +/, $line;
    }
    my @out;
    my $curline = '';
    for my $word (@words) {
        if (length($word) > $W) {
            if (length($curline)) {
                push @out, $curline;
                $curline = '';
            }
            while (length($word) > $W) {
                push @out, substr($word, 0, $W, '');
            }
            $curline = $word;
        } else {
            if (length($curline) == 0) {
                $curline = $word;
            } elsif (length($curline) + 1 + length($word) <= $W) {
                $curline .= ' ' . $word;
            } else {
                push @out, $curline;
                $curline = $word;
            }
        }
    }
    push @out, $curline if length($curline);
    push @out_paras, \@out;
}

my @final;
for my $i (0 .. $#out_paras) {
    push @final, @{ $out_paras[$i] };
    push @final, '' if $i < $#out_paras;
}

for my $l (@final) {
    print $l, "\n";
}

exit 0;
