#!/usr/bin/perl
use strict;
use warnings;
use bigint;

while (defined(my $line = <STDIN>)) {
    chomp $line;
    next if $line =~ /^\s*$/;

    my $pos = 0;
    my $len = length($line);
    my $ok = eval {
        my $val = parse_expr(\$line, \$pos, $len);
        skip_ws(\$line, \$pos, $len);
        die "trailing\n" if $pos < $len;
        $val;
    };

    if (!defined $ok) {
        print "ERR parse\n";
        next;
    }

    my $res = eval { $ok->() };
    if ($@) {
        if ($@ =~ /div0/) {
            print "ERR div0\n";
        } else {
            print "ERR parse\n";
        }
        next;
    }
    print "$res\n";
}

sub skip_ws {
    my ($sref, $pref, $len) = @_;
    while ($$pref < $len && substr($$sref, $$pref, 1) =~ /\s/) {
        $$pref++;
    }
}

sub parse_expr {
    my ($sref, $pref, $len) = @_;
    my $left = parse_term($sref, $pref, $len);
    while (1) {
        skip_ws($sref, $pref, $len);
        last if $$pref >= $len;
        my $c = substr($$sref, $$pref, 1);
        last unless $c eq '+' || $c eq '-';
        $$pref++;
        my $right = parse_term($sref, $pref, $len);
        my $op = $c;
        my $l = $left;
        $left = sub {
            my $a = $l->();
            my $b = $right->();
            return $op eq '+' ? $a + $b : $a - $b;
        };
    }
    return $left;
}

sub parse_term {
    my ($sref, $pref, $len) = @_;
    my $left = parse_unary($sref, $pref, $len);
    while (1) {
        skip_ws($sref, $pref, $len);
        last if $$pref >= $len;
        my $c = substr($$sref, $$pref, 1);
        last unless $c eq '*' || $c eq '/' || $c eq '%';
        $$pref++;
        my $right = parse_unary($sref, $pref, $len);
        my $op = $c;
        my $l = $left;
        $left = sub {
            my $a = $l->();
            my $b = $right->();
            if ($op eq '*') {
                return $a * $b;
            }
            if ($b == 0) {
                die "div0\n";
            }
            my $q = int_div($a, $b);
            if ($op eq '/') {
                return $q;
            } else {
                return $a - $q * $b;
            }
        };
    }
    return $left;
}

# Integer division truncating toward zero
sub int_div {
    my ($a, $b) = @_;
    my $q = $a / $b;
    # bigint / already truncates toward zero, but ensure:
    if (($a < 0) != ($b < 0) && $q * $b != $a) {
        # q is floor; adjust to truncate toward zero
        $q = $q + 1;
    }
    return $q;
}

sub parse_unary {
    my ($sref, $pref, $len) = @_;
    skip_ws($sref, $pref, $len);
    die "eof\n" if $$pref >= $len;
    my $c = substr($$sref, $$pref, 1);
    if ($c eq '-') {
        $$pref++;
        my $inner = parse_unary($sref, $pref, $len);
        return sub { -$inner->() };
    }
    return parse_atom($sref, $pref, $len);
}

sub parse_atom {
    my ($sref, $pref, $len) = @_;
    skip_ws($sref, $pref, $len);
    die "eof\n" if $$pref >= $len;
    my $c = substr($$sref, $$pref, 1);
    if ($c eq '(') {
        $$pref++;
        my $inner = parse_expr($sref, $pref, $len);
        skip_ws($sref, $pref, $len);
        die "expected )\n" if $$pref >= $len || substr($$sref, $$pref, 1) ne ')';
        $$pref++;
        return $inner;
    }
    if ($c =~ /[0-9]/) {
        my $start = $$pref;
        while ($$pref < $len && substr($$sref, $$pref, 1) =~ /[0-9]/) {
            $$pref++;
        }
        my $num = substr($$sref, $start, $$pref - $start);
        return sub { $num + 0 };
    }
    die "unexpected\n";
}
