use strict;
use warnings;
my $s = 0;
while (my $l = <STDIN>) {
    $s += $_ for split ' ', $l;
}
print "$s\n";
