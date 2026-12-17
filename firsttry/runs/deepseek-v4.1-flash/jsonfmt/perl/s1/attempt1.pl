#!/usr/bin/perl
use strict;
use warnings;
use utf8;
binmode(STDIN,  ':raw');
binmode(STDOUT, ':raw');

my $input = do { local $/; <STDIN> };
$input = '' unless defined $input;

# ---------- JSON parser ----------
my $pos = 0;
my $len = length($input);
my $err = 0;

sub fail { $err = 1; die "ERR\n"; }

sub skip_ws {
    while ($pos < $len) {
        my $c = substr($input, $pos, 1);
        last unless $c eq ' ' || $c eq "\t" || $c eq "\r" || $c eq "\n";
        $pos++;
    }
}

sub parse_value {
    skip_ws();
    fail() if $pos >= $len;
    my $c = substr($input, $pos, 1);
    if ($c eq '{') { return parse_object(); }
    if ($c eq '[') { return parse_array(); }
    if ($c eq '"') { return parse_string(); }
    if ($c eq 't') {
        fail() unless substr($input, $pos, 4) eq 'true';
        $pos += 4;
        return ['lit', 'true'];
    }
    if ($c eq 'f') {
        fail() unless substr($input, $pos, 5) eq 'false';
        $pos += 5;
        return ['lit', 'false'];
    }
    if ($c eq 'n') {
        fail() unless substr($input, $pos, 4) eq 'null';
        $pos += 4;
        return ['lit', 'null'];
    }
    if ($c eq '-' || ($c =~ /[0-9]/)) {
        return parse_number();
    }
    fail();
}

sub parse_number {
    my $start = $pos;
    my $c = substr($input, $pos, 1);
    if ($c eq '-') {
        $pos++;
        fail() if $pos >= $len;
        $c = substr($input, $pos, 1);
    }
    # int part
    if ($c eq '0') {
        $pos++;
        $c = $pos < $len ? substr($input, $pos, 1) : '';
        fail() if $c =~ /[0-9]/;
    } elsif ($c =~ /[1-9]/) {
        $pos++;
        while ($pos < $len && substr($input, $pos, 1) =~ /[0-9]/) { $pos++; }
    } else {
        fail();
    }
    # frac
    if ($pos < $len && substr($input, $pos, 1) eq '.') {
        $pos++;
        fail() if $pos >= $len;
        my $d = substr($input, $pos, 1);
        fail() unless $d =~ /[0-9]/;
        $pos++;
        while ($pos < $len && substr($input, $pos, 1) =~ /[0-9]/) { $pos++; }
    }
    # exp
    if ($pos < $len && (substr($input, $pos, 1) eq 'e' || substr($input, $pos, 1) eq 'E')) {
        $pos++;
        fail() if $pos >= $len;
        my $s = substr($input, $pos, 1);
        if ($s eq '+' || $s eq '-') { $pos++; }
        fail() if $pos >= $len;
        my $d = substr($input, $pos, 1);
        fail() unless $d =~ /[0-9]/;
        $pos++;
        while ($pos < $len && substr($input, $pos, 1) =~ /[0-9]/) { $pos++; }
    }
    my $text = substr($input, $start, $pos - $start);
    return ['num', $text];
}

sub parse_string {
    # assumes current char is '"'
    $pos++;
    my @units; # array of code points (may include surrogate halves)
    while (1) {
        fail() if $pos >= $len;
        my $c = substr($input, $pos, 1);
        if ($c eq '"') {
            $pos++;
            last;
        }
        if ($c eq '\\') {
            $pos++;
            fail() if $pos >= $len;
            my $e = substr($input, $pos, 1);
            $pos++;
            if ($e eq '"') { push @units, 0x22; }
            elsif ($e eq '\\') { push @units, 0x5C; }
            elsif ($e eq '/') { push @units, 0x2F; }
            elsif ($e eq 'b') { push @units, 0x08; }
            elsif ($e eq 'f') { push @units, 0x0C; }
            elsif ($e eq 'n') { push @units, 0x0A; }
            elsif ($e eq 'r') { push @units, 0x0D; }
            elsif ($e eq 't') { push @units, 0x09; }
            elsif ($e eq 'u') {
                fail() if $pos + 4 > $len;
                my $hex = substr($input, $pos, 4);
                fail() unless $hex =~ /\A[0-9a-fA-F]{4}\z/;
                $pos += 4;
                push @units, hex($hex);
            } else {
                fail();
            }
        } else {
            my $o = ord($c);
            fail() if $o < 0x20;
            push @units, $o;
            $pos++;
        }
    }
    return ['str', \@units];
}

sub parse_object {
    $pos++; # consume {
    my %members;
    my @order;
    skip_ws();
    if ($pos < $len && substr($input, $pos, 1) eq '}') {
        $pos++;
        return ['obj', []];
    }
    while (1) {
        skip_ws();
        fail() if $pos >= $len;
        fail() unless substr($input, $pos, 1) eq '"';
        my $k = parse_string();
        my $key_units = $k->[1];
        skip_ws();
        fail() if $pos >= $len;
        fail() unless substr($input, $pos, 1) eq ':';
        $pos++;
        my $v = parse_value();
        my $key = join(',', @$key_units);
        push @order, $key unless exists $members{$key};
        $members{$key} = { units => $key_units, val => $v };
        skip_ws();
        fail() if $pos >= $len;
        my $c = substr($input, $pos, 1);
        if ($c eq ',') { $pos++; next; }
        if ($c eq '}') { $pos++; last; }
        fail();
    }
    my @entries;
    for my $k (@order) {
        push @entries, { key => $members{$k}{units}, val => $members{$k}{val} };
    }
    return ['obj', \@entries];
}

sub parse_array {
    $pos++; # consume [
    my @elems;
    skip_ws();
    if ($pos < $len && substr($input, $pos, 1) eq ']') {
        $pos++;
        return ['arr', []];
    }
    while (1) {
        my $v = parse_value();
        push @elems, $v;
        skip_ws();
        fail() if $pos >= $len;
        my $c = substr($input, $pos, 1);
        if ($c eq ',') { $pos++; next; }
        if ($c eq ']') { $pos++; last; }
        fail();
    }
    return ['arr', \@elems];
}

# ---------- Output ----------

sub utf16_key {
    # convert array of code points (may include surrogates) to list of UTF-16 code units
    my @units;
    for my $cp (@_) {
        if ($cp >= 0xD800 && $cp <= 0xDBFF) {
            push @units, $cp;
        } elsif ($cp >= 0xDC00 && $cp <= 0xDFFF) {
            push @units, $cp;
        } elsif ($cp > 0xFFFF) {
            my $x = $cp - 0x10000;
            push @units, 0xD800 + ($x >> 10);
            push @units, 0xDC00 + ($x & 0x3FF);
        } else {
            push @units, $cp;
        }
    }
    return \@units;
}

sub cmp_utf16 {
    my ($a, $b) = @_;
    my $ua = utf16_key($a);
    my $ub = utf16_key($b);
    my $n = @$ua < @$ub ? @$ua : @$ub;
    for my $i (0..$n-1) {
        return $ua->[$i] <=> $ub->[$i] if $ua->[$i] != $ub->[$i];
    }
    return @$ua <=> @$ub;
}

sub encode_string {
    my ($units) = @_;
    my $out = '"';
    my $n = scalar @$units;
    my $i = 0;
    while ($i < $n) {
        my $cp = $units->[$i];
        if ($cp >= 0xD800 && $cp <= 0xDBFF) {
            if ($i + 1 < $n && $units->[$i+1] >= 0xDC00 && $units->[$i+1] <= 0xDFFF) {
                my $hi = $cp;
                my $lo = $units->[$i+1];
                my $code = 0x10000 + (($hi - 0xD800) << 10) + ($lo - 0xDC00);
                $out .= chr($code);
                $i += 2;
                next;
            } else {
                $out .= sprintf('\\u%04x', $cp);
                $i++;
                next;
            }
        }
        if ($cp >= 0xDC00 && $cp <= 0xDFFF) {
            $out .= sprintf('\\u%04x', $cp);
            $i++;
            next;
        }
        if ($cp == 0x22) { $out .= '\\"'; }
        elsif ($cp == 0x5C) { $out .= '\\\\'; }
        elsif ($cp == 0x0A) { $out .= '\\n'; }
        elsif ($cp == 0x09) { $out .= '\\t'; }
        elsif ($cp == 0x0D) { $out .= '\\r'; }
        elsif ($cp < 0x20) { $out .= sprintf('\\u%04x', $cp); }
        else { $out .= chr($cp); }
        $i++;
    }
    $out .= '"';
    return $out;
}

sub emit {
    my ($node, $indent) = @_;
    my $t = $node->[0];
    if ($t eq 'lit') { return $node->[1]; }
    if ($t eq 'num') { return $node->[1]; }
    if ($t eq 'str') { return encode_string($node->[1]); }
    if ($t eq 'arr') {
        my $els = $node->[1];
        return '[]' unless @$els;
        my $pad = '  ' x ($indent + 1);
        my $close = '  ' x $indent;
        my @lines;
        for my $e (@$els) {
            push @lines, $pad . emit($e, $indent + 1);
        }
        return "[\n" . join(",\n", @lines) . "\n" . $close . "]";
    }
    if ($t eq 'obj') {
        my $entries = $node->[1];
        return '{}' unless @$entries;
        my @sorted = sort { cmp_utf16($a->{key}, $b->{key}) } @$entries;
        my $pad = '  ' x ($indent + 1);
        my $close = '  ' x $indent;
        my @lines;
        for my $e (@sorted) {
            push @lines, $pad . encode_string($e->{key}) . ': ' . emit($e->{val}, $indent + 1);
        }
        return "{\n" . join(",\n", @lines) . "\n" . $close . "}";
    }
    die "unknown node";
}

# ---------- Main ----------
my $result;
eval {
    skip_ws();
    fail() if $pos >= $len;
    $result = parse_value();
    skip_ws();
    fail() if $pos != $len;
    1;
};
if (!$result) {
    print "ERR\n";
    exit 0;
}

my $out = emit($result, 0);
print $out, "\n";
exit 0;
