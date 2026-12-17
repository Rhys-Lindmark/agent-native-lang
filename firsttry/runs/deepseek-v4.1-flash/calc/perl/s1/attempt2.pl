use strict;
use warnings;

while (defined(my $line = <STDIN>)) {
    chomp $line;
    next if $line =~ /^\s*$/;

    my $pos = 0;
    my $len = length($line);
    my $parse_ok = 1;
    my $div0 = 0;

    my ($parse_expr, $parse_term, $parse_unary, $parse_atom, $skip_spaces);

    $skip_spaces = sub {
        $pos++ while $pos < $len && substr($line, $pos, 1) eq ' ';
    };

    $parse_expr = sub {
        my $node = $parse_term->();
        return undef unless $parse_ok;
        while (1) {
            $skip_spaces->();
            last if $pos >= $len;
            my $c = substr($line, $pos, 1);
            if ($c eq '+' || $c eq '-') {
                $pos++;
                my $rhs = $parse_term->();
                return undef unless $parse_ok;
                $node = ['bin', $c, $node, $rhs];
            } else {
                last;
            }
        }
        return $node;
    };

    $parse_term = sub {
        my $node = $parse_unary->();
        return undef unless $parse_ok;
        while (1) {
            $skip_spaces->();
            last if $pos >= $len;
            my $c = substr($line, $pos, 1);
            if ($c eq '*' || $c eq '/' || $c eq '%') {
                $pos++;
                my $rhs = $parse_unary->();
                return undef unless $parse_ok;
                $node = ['bin', $c, $node, $rhs];
            } else {
                last;
            }
        }
        return $node;
    };

    $parse_unary = sub {
        $skip_spaces->();
        if ($pos < $len && substr($line, $pos, 1) eq '-') {
            $pos++;
            my $operand = $parse_unary->();
            return undef unless $parse_ok;
            return ['neg', $operand];
        }
        return $parse_atom->();
    };

    $parse_atom = sub {
        $skip_spaces->();
        if ($pos >= $len) {
            $parse_ok = 0;
            return undef;
        }
        my $c = substr($line, $pos, 1);
        if ($c eq '(') {
            $pos++;
            my $inner = $parse_expr->();
            return undef unless $parse_ok;
            $skip_spaces->();
            if ($pos >= $len || substr($line, $pos, 1) ne ')') {
                $parse_ok = 0;
                return undef;
            }
            $pos++;
            return $inner;
        } elsif ($c =~ /[0-9]/) {
            my $start = $pos;
            $pos++ while $pos < $len && substr($line, $pos, 1) =~ /[0-9]/;
            my $num = substr($line, $start, $pos - $start);
            return ['num', $num];
        } else {
            $parse_ok = 0;
            return undef;
        }
    };

    my $expr = $parse_expr->();
    if ($parse_ok) {
        $skip_spaces->();
        if ($pos != $len) {
            $parse_ok = 0;
        }
    }

    if (!$parse_ok) {
        print "ERR parse\n";
    } else {
        my $eval_node;
        $eval_node = sub {
            my ($node) = @_;
            my $type = $node->[0];
            if ($type eq 'num') {
                return $node->[1];
            } elsif ($type eq 'neg') {
                return -$eval_node->($node->[1]);
            } elsif ($type eq 'bin') {
                my $op = $node->[1];
                my $l = $eval_node->($node->[2]);
                my $r = $eval_node->($node->[3]);
                if ($op eq '+') {
                    return $l + $r;
                } elsif ($op eq '-') {
                    return $l - $r;
                } elsif ($op eq '*') {
                    return $l * $r;
                } elsif ($op eq '/') {
                    if ($r == 0) {
                        $div0 = 1;
                        return 0;
                    }
                    return int($l / $r);
                } elsif ($op eq '%') {
                    if ($r == 0) {
                        $div0 = 1;
                        return 0;
                    }
                    my $q = int($l / $r);
                    return $l - $q * $r;
                }
            }
            return 0;
        };
        my $val = $eval_node->($expr);
        if ($div0) {
            print "ERR div0\n";
        } else {
            print "$val\n";
        }
    }
}
