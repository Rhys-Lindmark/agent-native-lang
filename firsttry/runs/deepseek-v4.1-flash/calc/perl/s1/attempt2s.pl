use strict;
use warnings;
use Math::BigInt;

while (defined(my $line = <STDIN>)) {
    chomp $line;
    next if $line =~ /^\s*$/;

    my $pos = 0;
    my $len = length($line);
    my $parse_ok = 1;
    my $div0 = 0;

    my $expr = parse_expr();
    if ($parse_ok) {
        skip_spaces();
        if ($pos != $len) {
            $parse_ok = 0;
        }
    }

    if (!$parse_ok) {
        print "ERR parse\n";
    } else {
        my $val = eval_node($expr);
        if ($div0) {
            print "ERR div0\n";
        } else {
            print "$val\n";
        }
    }

    sub skip_spaces {
        $pos++ while $pos < $len && substr($line, $pos, 1) eq ' ';
    }

    sub parse_expr {
        my $node = parse_term();
        return undef unless $parse_ok;
        while (1) {
            skip_spaces();
            last if $pos >= $len;
            my $c = substr($line, $pos, 1);
            if ($c eq '+' || $c eq '-') {
                $pos++;
                my $rhs = parse_term();
                return undef unless $parse_ok;
                $node = ['bin', $c, $node, $rhs];
            } else {
                last;
            }
        }
        return $node;
    }

    sub parse_term {
        my $node = parse_unary();
        return undef unless $parse_ok;
        while (1) {
            skip_spaces();
            last if $pos >= $len;
            my $c = substr($line, $pos, 1);
            if ($c eq '*' || $c eq '/' || $c eq '%') {
                $pos++;
                my $rhs = parse_unary();
                return undef unless $parse_ok;
                $node = ['bin', $c, $node, $rhs];
            } else {
                last;
            }
        }
        return $node;
    }

    sub parse_unary {
        skip_spaces();
        if ($pos < $len && substr($line, $pos, 1) eq '-') {
            $pos++;
            my $operand = parse_unary();
            return undef unless $parse_ok;
            return ['neg', $operand];
        }
        return parse_atom();
    }

    sub parse_atom {
        skip_spaces();
        if ($pos >= $len) {
            $parse_ok = 0;
            return undef;
        }
        my $c = substr($line, $pos, 1);
        if ($c eq '(') {
            $pos++;
            my $inner = parse_expr();
            return undef unless $parse_ok;
            skip_spaces();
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
            return ['num', Math::BigInt->new($num)];
        } else {
            $parse_ok = 0;
            return undef;
        }
    }

    sub eval_node {
        my ($node) = @_;
        my $type = $node->[0];
        if ($type eq 'num') {
            return $node->[1]->copy();
        } elsif ($type eq 'neg') {
            return eval_node($node->[1])->bneg();
        } elsif ($type eq 'bin') {
            my $op = $node->[1];
            my $l = eval_node($node->[2]);
            my $r = eval_node($node->[3]);
            if ($op eq '+') {
                return $l->badd($r);
            } elsif ($op eq '-') {
                return $l->bsub($r);
            } elsif ($op eq '*') {
                return $l->bmul($r);
            } elsif ($op eq '/') {
                if ($r->is_zero()) {
                    $div0 = 1;
                    return Math::BigInt->new(0);
                }
                # integer division truncating toward zero
                my $q = $l->copy()->bdiv($r);
                # bdiv returns floor division in list context; in scalar it's floor too
                # Need truncation toward zero: if signs differ and remainder != 0, adjust
                my $rem = $l->copy()->bmod($r);
                if ($rem->is_zero()) {
                    return $q;
                }
                # check if signs differ
                my $l_neg = $l->is_neg();
                my $r_neg = $r->is_neg();
                if ($l_neg != $r_neg) {
                    # floor division gave one too low; add 1
                    $q->binc();
                }
                return $q;
            } elsif ($op eq '%') {
                if ($r->is_zero()) {
                    $div0 = 1;
                    return Math::BigInt->new(0);
                }
                # remainder with sign of left operand
                # compute truncated quotient
                my $q = $l->copy()->bdiv($r);
                my $rem = $l->copy()->bmod($r);
                if (!$rem->is_zero()) {
                    my $l_neg = $l->is_neg();
                    my $r_neg = $r->is_neg();
                    if ($l_neg != $r_neg) {
                        $q->binc();
                    }
                }
                # remainder = l - q*r
                my $result = $l->copy()->bsub($q->copy()->bmul($r));
                return $result;
            }
        }
        return Math::BigInt->new(0);
    }
}
