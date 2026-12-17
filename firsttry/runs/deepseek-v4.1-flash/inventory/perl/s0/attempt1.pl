use strict;
use warnings;

my %stock;      # sku => total units in warehouse
my %reserved;   # order => { sku => ..., qty => ... }
my %order_state;# order => 'reserved' | 'shipped' | 'cancelled'
my %used_orders;# order => 1 (any order id ever seen with RESERVE)

sub is_positive_int {
    my ($s) = @_;
    return 0 unless defined $s;
    return $s =~ /\A[1-9][0-9]*\z/;
}

sub available {
    my ($sku) = @_;
    my $total = $stock{$sku} // 0;
    my $held = 0;
    for my $o (keys %reserved) {
        next unless $order_state{$o} eq 'reserved';
        if ($reserved{$o}{sku} eq $sku) {
            $held += $reserved{$o}{qty};
        }
    }
    return ($total - $held, $held);
}

while (defined(my $line = <STDIN>)) {
    chomp $line;
    $line =~ s/\r$//;
    next if $line =~ /^\s*$/;
    my @tok = split /\s+/, $line;
    shift @tok while @tok && $tok[0] eq '';
    my $cmd = shift @tok;
    $cmd = '' unless defined $cmd;

    if ($cmd eq 'ADD') {
        if (@tok != 2) { print "ERR bad command\n"; next; }
        my ($sku, $q) = @tok;
        if (!is_positive_int($q)) { print "ERR qty\n"; next; }
        $stock{$sku} = ($stock{$sku} // 0) + $q;
        print "OK\n";
    }
    elsif ($cmd eq 'RESERVE') {
        if (@tok != 3) { print "ERR bad command\n"; next; }
        my ($order, $sku, $q) = @tok;
        if (exists $used_orders{$order}) { print "ERR order exists\n"; next; }
        if (!is_positive_int($q)) { print "ERR qty\n"; next; }
        if (!exists $stock{$sku}) { print "ERR unknown sku\n"; next; }
        my ($avail) = available($sku);
        if ($q > $avail) { print "ERR insufficient\n"; next; }
        $used_orders{$order} = 1;
        $reserved{$order} = { sku => $sku, qty => $q };
        $order_state{$order} = 'reserved';
        print "OK\n";
    }
    elsif ($cmd eq 'SHIP') {
        if (@tok != 1) { print "ERR bad command\n"; next; }
        my ($order) = @tok;
        if (!exists $used_orders{$order}) { print "ERR unknown order\n"; next; }
        if ($order_state{$order} ne 'reserved') { print "ERR not reserved\n"; next; }
        my $r = $reserved{$order};
        $stock{$r->{sku}} -= $r->{qty};
        $order_state{$order} = 'shipped';
        print "OK\n";
    }
    elsif ($cmd eq 'CANCEL') {
        if (@tok != 1) { print "ERR bad command\n"; next; }
        my ($order) = @tok;
        if (!exists $used_orders{$order}) { print "ERR unknown order\n"; next; }
        if ($order_state{$order} ne 'reserved') { print "ERR not reserved\n"; next; }
        $order_state{$order} = 'cancelled';
        print "OK\n";
    }
    elsif ($cmd eq 'STOCK') {
        if (@tok != 1) { print "ERR bad command\n"; next; }
        my ($sku) = @tok;
        if (!exists $stock{$sku}) { print "ERR unknown sku\n"; next; }
        my ($a, $r) = available($sku);
        print "$a $r\n";
    }
    else {
        print "ERR bad command\n";
    }
}

exit 0;
