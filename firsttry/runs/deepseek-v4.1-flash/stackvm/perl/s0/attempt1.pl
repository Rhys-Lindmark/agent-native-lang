use strict;
use warnings;

my @lines = <STDIN>;
my @instrs;          # each: { op => ..., args => [...] }
my %labels;          # name => instruction index
my $dup_label = 0;

# --- First pass: strip comments, find labels, collect instructions ---
for my $raw (@lines) {
    my $line = $raw;
    $line =~ s/#.*//;          # strip comment
    $line =~ s/^\s+//;
    $line =~ s/\s+$//;
    next if $line eq '';

    if ($line =~ /^([A-Za-z_][A-Za-z0-9_]*):$/) {
        my $name = $1;
        if (exists $labels{$name}) {
            $dup_label = 1;
        } else {
            $labels{$name} = scalar @instrs;
        }
        next;
    }

    my @parts = split /\s+/, $line;
    my $op = shift @parts;
    push @instrs, { op => $op, args => \@parts };
}

if ($dup_label) {
    print "ERR duplicate label\n";
    exit 0;
}

# --- Validation pass ---
my %arity = (
    push  => 1, add => 0, sub => 0, mul => 0,
    div   => 0, mod => 0, lt  => 0, eq  => 0,
    dup   => 0, swap => 0, over => 0, drop => 0,
    print => 0, jmp  => 1, jz   => 1, call => 1,
    ret   => 0, halt => 0,
);

my $bad = 0;
for my $ins (@instrs) {
    my $op = $ins->{op};
    my $args = $ins->{args};
    if (!exists $arity{$op}) { $bad = 1; last; }
    if (scalar(@$args) != $arity{$op}) { $bad = 1; last; }
    if ($op eq 'push') {
        if ($args->[0] !~ /^-?\d+$/) { $bad = 1; last; }
    }
    if ($op eq 'jmp' || $op eq 'jz' || $op eq 'call') {
        if (!exists $labels{$args->[0]}) { $bad = 2; last; }
    }
}

if ($bad == 1) {
    print "ERR bad instruction\n";
    exit 0;
} elsif ($bad == 2) {
    print "ERR unknown label\n";
    exit 0;
}

# --- Execution ---
my @stack;
my @callstack;
my $pc = 0;
my $steps = 0;
my $n = scalar @instrs;

sub underflow {
    print "ERR stack underflow\n";
    exit 0;
}

while (1) {
    if ($pc < 0 || $pc >= $n) {
        last;
    }
    $steps++;
    if ($steps > 100000) {
        print "ERR step limit\n";
        exit 0;
    }

    my $ins = $instrs[$pc];
    my $op = $ins->{op};
    my $args = $ins->{args};
    my $next = $pc + 1;

    if ($op eq 'push') {
        push @stack, $args->[0] + 0;
    } elsif ($op eq 'add' || $op eq 'sub' || $op eq 'mul'
          || $op eq 'div' || $op eq 'mod'
          || $op eq 'lt'  || $op eq 'eq') {
        underflow() if scalar(@stack) < 2;
        my $b = pop @stack;
        my $a = pop @stack;
        my $r;
        if ($op eq 'add') { $r = $a + $b; }
        elsif ($op eq 'sub') { $r = $a - $b; }
        elsif ($op eq 'mul') { $r = $a * $b; }
        elsif ($op eq 'div') {
            if ($b == 0) { print "ERR division by zero\n"; exit 0; }
            # truncated toward zero
            my $q = abs($a) / abs($b);
            $q = int($q);
            $q = -$q if (($a < 0) != ($b < 0));
            $r = $q;
        }
        elsif ($op eq 'mod') {
            if ($b == 0) { print "ERR division by zero\n"; exit 0; }
            my $q = abs($a) / abs($b);
            $q = int($q);
            $q = -$q if (($a < 0) != ($b < 0));
            $r = $a - $q * $b;
        }
        elsif ($op eq 'lt') { $r = ($a < $b) ? 1 : 0; }
        elsif ($op eq 'eq') { $r = ($a == $b) ? 1 : 0; }
        push @stack, $r;
    } elsif ($op eq 'dup') {
        underflow() if scalar(@stack) < 1;
        push @stack, $stack[-1];
    } elsif ($op eq 'swap') {
        underflow() if scalar(@stack) < 2;
        my $b = pop @stack;
        my $a = pop @stack;
        push @stack, $b, $a;
    } elsif ($op eq 'over') {
        underflow() if scalar(@stack) < 2;
        push @stack, $stack[-2];
    } elsif ($op eq 'drop') {
        underflow() if scalar(@stack) < 1;
        pop @stack;
    } elsif ($op eq 'print') {
        underflow() if scalar(@stack) < 1;
        print pop(@stack), "\n";
    } elsif ($op eq 'jmp') {
        $next = $labels{$args->[0]};
    } elsif ($op eq 'jz') {
        underflow() if scalar(@stack) < 1;
        my $v = pop @stack;
        $next = $labels{$args->[0]} if $v == 0;
    } elsif ($op eq 'call') {
        if (scalar(@callstack) >= 1000) {
            print "ERR call depth\n";
            exit 0;
        }
        push @callstack, $pc + 1;
        $next = $labels{$args->[0]};
    } elsif ($op eq 'ret') {
        if (!@callstack) {
            print "ERR return without call\n";
            exit 0;
        }
        $next = pop @callstack;
    } elsif ($op eq 'halt') {
        last;
    }

    $pc = $next;
}

exit 0;
