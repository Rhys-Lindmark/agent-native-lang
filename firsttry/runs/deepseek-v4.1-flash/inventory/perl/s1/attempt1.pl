use strict;
use warnings;

my %stock;      # sku => total units added
my %reserved;   # sku => units held by reserved orders
my %orders;     # order => { sku => ..., qty => ..., status => 'reserved'|'shipped'|'cancelled' }
my %used_order; # order id ever used

sub is_pos_int {
    my ($s) = @_;
    return 0 unless defined $s;
    return 0 unless $s =~ /\A[1-9][0-9]*\z/;
    return 1;
}

while (my $line = <STDIN>) {
    chomp $line;
    $line =~ s/\r$//;
    next if $line =~ /^\s*$/;
    my @t = split /\s+/, $line;
    # tokens separated by spaces; trim leading/trailing handled by split on whitespace
    # but split /\s+/ on a string with leading spaces gives empty first token; handle by grep
    @t = grep { length } split / /, $line;
    # re-split properly for arbitrary whitespace
    @t = split /\s+/, $line;
    shift @t while @t && $t[0] eq '';

    my $cmd = shift @t // '';

    if ($cmd eq 'ADD') {
        if (@t != 2) { print "ERR bad command\n"; next; }
        my ($sku, $q) = @t;
        if (!is_pos_int($q)) { print "ERR qty\n"; next; }
        $stock{$sku} = ($stock{$sku} // 0) + $q;
        print "OK\n";
    }
    elsif ($cmd eq 'RESERVE') {
        if (@t != 3) { print "ERR bad command\n"; next; }
        my ($order, $sku, $q) = @t;
        if (exists $used_order{$order}) { print "ERR order exists\n"; next; }
        if (!is_pos_int($q)) { print "ERR qty\n"; next; }
        if (!exists $stock{$sku}) { print "ERR unknown sku\n"; next; }
        my $avail = $stock{$sku} - ($reserved{$sku} // 0);
        if ($q > $avail) { print "ERR insufficient\n"; next; }
        $reserved{$sku} = ($reserved{$sku} // 0) + $q;
        $orders{$order} = { sku => $sku, qty => $q, status => 'reserved' };
        $used_order{$order} = 1;
        print "OK\n";
    }
    elsif ($cmd eq 'SHIP') {
        if (@t != 1) { print "ERR bad command\n"; next; }
        my ($order) = @t;
        if (!exists $used_order{$order}) { print "ERR unknown order\n"; next; }
        if ($orders{$order}{status} ne 'reserved') { print "ERR not reserved\n"; next; }
        my $o = $orders{$order};
        $stock{$o->{sku}} -= $o->{qty};
        $reserved{$o->{sku}} -= $o->{qty};
        $o->{status} = 'shipped';
        print "OK\n";
    }
    elsif ($cmd eq 'CANCEL') {
        if (@t != 1) { print "ERR bad command\n"; next; }
        my ($order) = @t;
        if (!exists $used_order{$order}) { print "ERR unknown order\n"; next; }
        if ($orders{$order}{status} ne 'reserved') { print "ERR not reserved\n"; next; }
        my $o = $orders{$order};
        $reserved{$o->{sku}} -= $o->{qty};
        $o->{status} = 'cancelled';
        print "OK\n";
    }
    elsif ($cmd eq 'STOCK') {
        if (@t != 1) { print "ERR bad command\n"; next; }
        my ($sku) = @t;
        if (!exists $stock{$sku}) { print "ERR unknown sku\n"; next; }
        my $r = $reserved{$sku} // 0;
        my $a = $stock{$sku} - $r;
        print "$a $r\n";
    }
    else {
        print "ERR bad command\n";
    }
}

exit 0;
