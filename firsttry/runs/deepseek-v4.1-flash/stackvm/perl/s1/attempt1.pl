use strict;
use warnings;

my @lines = <STDIN>;
chomp @lines;

my @code;      # array of [op, @operands]
my %labels;    # name -> index into @code
my @instr_lines; # for error ordering? we validate after building

my $label_dup = 0;

# First pass: strip comments, identify labels and instructions
for my $raw (@lines) {
    my $line = $raw;
    $line =~ s/#.*//;
    $line =~ s/^\s+//;
    $line =~ s/\s+$//;
    next if $line eq '';
    if ($line =~ /^([A-Za-z_][A-Za-z0-9_]*):$/) {
        my $name = $1;
        if (exists $labels{$name}) {
            $label_dup = 1;
        } else {
            $labels{$name} = scalar @code;
        }
        next;
    }
    my @parts = split /\s+/, $line;
    push @code, \@parts;
}

if ($label_dup) {
    print "ERR duplicate label\n";
    exit 0;
}

# Validate instructions
my %ops = (
    push => 1, add => 0, sub => 0, mul => 0, div => 0, mod => 0,
    lt => 0, eq => 0, dup => 0, swap => 0, over => 0, drop => 0,
    print => 0, jmp => 1, jz => 1, call => 1, ret => 0, halt => 0,
);

my $bad = 0;
my $unknown = 0;
for my $ins (@code) {
    my ($op, @args) = @$ins;
    if (!exists $ops{$op}) { $bad = 1; last; }
    my $need = $ops{$op};
    if (@args != $need) { $bad = 1; last; }
    if ($op eq 'push') {
        if ($args[0] !~ /^-?[0-9]+$/) { $bad = 1; last; }
    }
    if ($op eq 'jmp' || $op eq 'jz' || $op eq 'call') {
        if (!exists $labels{$args[0]}) { $unknown = 1; last; }
    }
}

if ($bad) {
    print "ERR bad instruction\n";
    exit 0;
}
if ($unknown) {
    print "ERR unknown label\n";
    exit 0;
}

# Execution
my @stack;
my @callstack;
my $pc = 0;
my $steps = 0;
my $n = scalar @code;
my $err = '';

sub fail {
    my ($msg) = @_;
    print "\n" if 0; # no-op
    # print output already printed as we go; then error
    print "$msg\n";
    exit 0;
}

# We need to print output as we go, then on error print error line.
# Since we print as we go, we just print error at end.

my $halted = 0;
while ($pc < $n) {
    $steps++;
    if ($steps > 100000) {
        print "ERR step limit\n";
        exit 0;
    }
    my $ins = $code[$pc];
    my ($op, @args) = @$ins;
    my $next = $pc + 1;

    if ($op eq 'push') {
        push @stack, $args[0] + 0;
    } elsif ($op eq 'add' || $op eq 'sub' || $op eq 'mul' || $op eq 'div'
             || $op eq 'mod' || $op eq 'lt' || $op eq 'eq') {
        if (@stack < 2) { print "ERR stack underflow\n"; exit 0; }
        my $b = pop @stack;
        my $a = pop @stack;
        my $r;
        if ($op eq 'add') { $r = $a + $b; }
        elsif ($op eq 'sub') { $r = $a - $b; }
        elsif ($op eq 'mul') { $r = $a * $b; }
        elsif ($op eq 'div') {
            if ($b == 0) { print "ERR division by zero\n"; exit 0; }
            # truncated toward zero
            my $q = int($a / $b);
            # Perl int truncates toward zero for floats; but for big ints use integer division
            # Use proper truncation toward zero:
            if ($a >= 0 && $b > 0 || $a < 0 && $b < 0) {
                $q = int($a / $b);
            } else {
                $q = -int(-$a / $b);
                # Actually int(-$a/$b) is wrong sign; do: -int(abs($a)/abs($b))
            }
            # Better: compute using abs
            my $sign = (($a < 0) xor ($b < 0)) ? -1 : 1;
            my $aa = $a < 0 ? -$a : $a;
            my $bb = $b < 0 ? -$b : $b;
            $q = $sign * int($aa / $bb);
            $r = $q;
        }
        elsif ($op eq 'mod') {
            if ($b == 0) { print "ERR division by zero\n"; exit 0; }
            my $sign = (($a < 0) xor ($b < 0)) ? -1 : 1;
            my $aa = $a < 0 ? -$a : $a;
            my $bb = $b < 0 ? -$b : $b;
            my $q = $sign * int($aa / $bb);
            $r = $a - $q * $b;
        }
        elsif ($op eq 'lt') { $r = ($a < $b) ? 1 : 0; }
        elsif ($op eq 'eq') { $r = ($a == $b) ? 1 : 0; }
        push @stack, $r;
    } elsif ($op eq 'dup') {
        if (@stack < 1) { print "ERR stack underflow\n"; exit 0; }
        push @stack, $stack[-1];
    } elsif ($op eq 'swap') {
        if (@stack < 2) { print "ERR stack underflow\n"; exit 0; }
        @stack[-1, -2] = @stack[-2, -1];
    } elsif ($op eq 'over') {
        if (@stack < 2) { print "ERR stack underflow\n"; exit 0; }
        push @stack, $stack[-2];
    } elsif ($op eq 'drop') {
        if (@stack < 1) { print "ERR stack underflow\n"; exit 0; }
        pop @stack;
    } elsif ($op eq 'print') {
        if (@stack < 1) { print "ERR stack underflow\n"; exit 0; }
        print pop(@stack), "\n";
    } elsif ($op eq 'jmp') {
        $next = $labels{$args[0]};
    } elsif ($op eq 'jz') {
        if (@stack < 1) { print "ERR stack underflow\n"; exit 0; }
        my $v = pop @stack;
        $next = $labels{$args[0]} if $v == 0;
    } elsif ($op eq 'call') {
        if (@callstack >= 1000) { print "ERR call depth\n"; exit 0; }
        push @callstack, $pc + 1;
        $next = $labels{$args[0]};
    } elsif ($op eq 'ret') {
        if (@callstack == 0) { print "ERR return without call\n"; exit 0; }
        $next = pop @callstack;
    } elsif ($op eq 'halt') {
        last;
    }
    $pc = $next;
}

exit 0;
