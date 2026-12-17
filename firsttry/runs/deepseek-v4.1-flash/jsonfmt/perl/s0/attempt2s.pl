#!/usr/bin/perl
use strict;
use warnings;
binmode(STDIN, ':raw');
binmode(STDOUT, ':raw');

my $input = do { local $/; <STDIN> };
$input = '' unless defined $input;

my $pos = 0;
my $len = length($input);

sub err { print "ERR\n"; exit 0; }

sub skip_ws {
    while ($pos < $len) {
        my $c = substr($input, $pos, 1);
        if ($c eq ' ' || $c eq "\t" || $c eq "\r" || $c eq "\n") { $pos++; }
        else { last; }
    }
}

my $MAX_DEPTH = 10000;
my $depth = 0;

sub parse_value {
    skip_ws();
    err() if $pos >= $len;
    my $c = substr($input, $pos, 1);
    if ($c eq '{') { return parse_object(); }
    if ($c eq '[') { return parse_array(); }
    if ($c eq '"') { return parse_string(); }
    if ($c eq 't') { return parse_literal('true'); }
    if ($c eq 'f') { return parse_literal('false'); }
    if ($c eq 'n') { return parse_literal('null'); }
    if ($c eq '-' || ($c ge '0' && $c le '9')) { return parse_number(); }
    err();
}

sub parse_literal {
    my ($lit) = @_;
    if (substr($input, $pos, length($lit)) eq $lit) {
        $pos += length($lit);
        return { type => 'lit', val => $lit };
    }
    err();
}

sub parse_number {
    my $start = $pos;
    if (substr($input, $pos, 1) eq '-') { $pos++; }
    err() if $pos >= $len;
    my $c = substr($input, $pos, 1);
    if ($c eq '0') {
        $pos++;
    } elsif ($c ge '1' && $c le '9') {
        $pos++;
        while ($pos < $len) {
            $c = substr($input, $pos, 1);
            last unless ($c ge '0' && $c le '9');
            $pos++;
        }
    } else {
        err();
    }
    if ($pos < $len && substr($input, $pos, 1) eq '.') {
        $pos++;
        err() if $pos >= $len;
        $c = substr($input, $pos, 1);
        err() unless ($c ge '0' && $c le '9');
        while ($pos < $len) {
            $c = substr($input, $pos, 1);
            last unless ($c ge '0' && $c le '9');
            $pos++;
        }
    }
    if ($pos < $len) {
        $c = substr($input, $pos, 1);
        if ($c eq 'e' || $c eq 'E') {
            $pos++;
            if ($pos < $len) {
                $c = substr($input, $pos, 1);
                if ($c eq '+' || $c eq '-') { $pos++; }
            }
            err() if $pos >= $len;
            $c = substr($input, $pos, 1);
            err() unless ($c ge '0' && $c le '9');
            while ($pos < $len) {
                $c = substr($input, $pos, 1);
                last unless ($c ge '0' && $c le '9');
                $pos++;
            }
        }
    }
    my $text = substr($input, $start, $pos - $start);
    return { type => 'num', val => $text };
}

sub parse_string {
    $pos++;
    my @units;
    while (1) {
        err() if $pos >= $len;
        my $c = substr($input, $pos, 1);
        my $o = ord($c);
        if ($c eq '"') {
            $pos++;
            last;
        }
        if ($c eq '\\') {
            $pos++;
            err() if $pos >= $len;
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
                err() if $pos + 4 > $len;
                my $hex = substr($input, $pos, 4);
                err() unless $hex =~ /^[0-9a-fA-F]{4}$/;
                $pos += 4;
                push @units, hex($hex);
            } else {
                err();
            }
        } elsif ($o < 0x20) {
            err();
        } elsif ($o < 0x80) {
            push @units, $o;
            $pos++;
        } else {
            my $need;
            my $cp;
            if ($o >= 0xC2 && $o <= 0xDF) { $need = 1; $cp = $o & 0x1F; }
            elsif ($o >= 0xE0 && $o <= 0xEF) { $need = 2; $cp = $o & 0x0F; }
            elsif ($o >= 0xF0 && $o <= 0xF4) { $need = 3; $cp = $o & 0x07; }
            else { err(); }
            err() if $pos + 1 + $need > $len;
            for my $i (1..$need) {
                my $b = ord(substr($input, $pos + $i, 1));
                err() unless ($b & 0xC0) == 0x80;
                $cp = ($cp << 6) | ($b & 0x3F);
            }
            if ($need == 1) { err() if $cp < 0x80; }
            elsif ($need == 2) { err() if $cp < 0x800; err() if $cp >= 0xD800 && $cp <= 0xDFFF; }
            elsif ($need == 3) { err() if $cp < 0x10000; err() if $cp > 0x10FFFF; }
            $pos += 1 + $need;
            if ($cp >= 0x10000) {
                $cp -= 0x10000;
                push @units, 0xD800 + ($cp >> 10);
                push @units, 0xDC00 + ($cp & 0x3FF);
            } else {
                push @units, $cp;
            }
        }
    }
    return { type => 'str', units => \@units };
}

sub parse_array {
    $depth++;
    err() if $depth > $MAX_DEPTH;
    $pos++;
    my @items;
    skip_ws();
    if ($pos < $len && substr($input, $pos, 1) eq ']') {
        $pos++;
        $depth--;
        return { type => 'arr', items => \@items };
    }
    while (1) {
        my $v = parse_value();
        push @items, $v;
        skip_ws();
        err() if $pos >= $len;
        my $c = substr($input, $pos, 1);
        if ($c eq ',') { $pos++; }
        elsif ($c eq ']') { $pos++; last; }
        else { err(); }
    }
    $depth--;
    return { type => 'arr', items => \@items };
}

sub parse_object {
    $depth++;
    err() if $depth > $MAX_DEPTH;
    $pos++;
    my %map;
    my @order;
    skip_ws();
    if ($pos < $len && substr($input, $pos, 1) eq '}') {
        $pos++;
        $depth--;
        return { type => 'obj', map => \%map, order => \@order };
    }
    while (1) {
        skip_ws();
        err() if $pos >= $len;
        err() unless substr($input, $pos, 1) eq '"';
        my $k = parse_string();
        skip_ws();
        err() if $pos >= $len;
        err() unless substr($input, $pos, 1) eq ':';
        $pos++;
        my $v = parse_value();
        my $key = pack('n*', @{$k->{units}});
        if (!exists $map{$key}) { push @order, $key; }
        $map{$key} = { key => $k, val => $v };
        skip_ws();
        err() if $pos >= $len;
        my $c = substr($input, $pos, 1);
        if ($c eq ',') { $pos++; }
        elsif ($c eq '}') { $pos++; last; }
        else { err(); }
    }
    $depth--;
    return { type => 'obj', map => \%map, order => \@order };
}

sub utf16_cmp {
    my ($a, $b) = @_;
    my $la = scalar @$a;
    my $lb = scalar @$b;
    my $n = $la < $lb ? $la : $lb;
    for my $i (0..$n-1) {
        return $a->[$i] <=> $b->[$i] if $a->[$i] != $b->[$i];
    }
    return $la <=> $lb;
}

sub utf8_encode {
    my ($cp) = @_;
    if ($cp < 0x80) {
        return chr($cp);
    } elsif ($cp < 0x800) {
        return chr(0xC0 | ($cp >> 6)) . chr(0x80 | ($cp & 0x3F));
    } elsif ($cp < 0x10000) {
        return chr(0xE0 | ($cp >> 12))
             . chr(0x80 | (($cp >> 6) & 0x3F))
             . chr(0x80 | ($cp & 0x3F));
    } else {
        return chr(0xF0 | ($cp >> 18))
             . chr(0x80 | (($cp >> 12) & 0x3F))
             . chr(0x80 | (($cp >> 6) & 0x3F))
             . chr(0x80 | ($cp & 0x3F));
    }
}

sub encode_string {
    my ($units) = @_;
    my $out = '"';
    my $i = 0;
    my $n = scalar @$units;
    while ($i < $n) {
        my $u = $units->[$i];
        if ($u >= 0xD800 && $u <= 0xDBFF) {
            if ($i + 1 < $n && $units->[$i+1] >= 0xDC00 && $units->[$i+1] <= 0xDFFF) {
                my $cp = 0x10000 + (($u - 0xD800) << 10) + ($units->[$i+1] - 0xDC00);
                $out .= utf8_encode($cp);
                $i += 2;
                next;
            } else {
                $out .= sprintf('\\u%04x', $u);
                $i++;
                next;
            }
        } elsif ($u >= 0xDC00 && $u <= 0xDFFF) {
            $out .= sprintf('\\u%04x', $u);
            $i++;
            next;
        }
        if ($u == 0x22) { $out .= '\\"'; }
        elsif ($u == 0x5C) { $out .= '\\\\'; }
        elsif ($u == 0x0A) { $out .= '\\n'; }
        elsif ($u == 0x09) { $out .= '\\t'; }
        elsif ($u == 0x0D) { $out .= '\\r'; }
        elsif ($u < 0x20) { $out .= sprintf('\\u%04x', $u); }
        else { $out .= utf8_encode($u); }
        $i++;
    }
    $out .= '"';
    return $out;
}

sub output_value {
    my ($v, $indent) = @_;
    my $t = $v->{type};
    if ($t eq 'lit') { return $v->{val}; }
    if ($t eq 'num') { return $v->{val}; }
    if ($t eq 'str') { return encode_string($v->{units}); }
    if ($t eq 'arr') {
        my @items = @{$v->{items}};
        return '[]' unless @items;
        my $pad = '  ' x ($indent + 1);
        my $endpad = '  ' x $indent;
        my @parts;
        for my $it (@items) {
            push @parts, $pad . output_value($it, $indent + 1);
        }
        return "[\n" . join(",\n", @parts) . "\n" . $endpad . "]";
    }
    if ($t eq 'obj') {
        my @keys = @{$v->{order}};
        return '{}' unless @keys;
        my @sorted = sort {
            utf16_cmp($v->{map}{$a}{key}{units}, $v->{map}{$b}{key}{units})
        } @keys;
        my $pad = '  ' x ($indent + 1);
        my $endpad = '  ' x $indent;
        my @parts;
        for my $k (@sorted) {
            my $entry = $v->{map}{$k};
            my $kstr = encode_string($entry->{key}{units});
            my $vstr = output_value($entry->{val}, $indent + 1);
            push @parts, $pad . $kstr . ': ' . $vstr;
        }
        return "{\n" . join(",\n", @parts) . "\n" . $endpad . "}";
    }
    err();
}

skip_ws();
err() if $pos >= $len;
my $root = parse_value();
skip_ws();
err() if $pos != $len;

my $out = output_value($root, 0);
print $out, "\n";
exit 0;
