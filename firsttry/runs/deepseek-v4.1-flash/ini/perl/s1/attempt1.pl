#!/usr/bin/perl
use strict;
use warnings;

my %sections;
my $current_section;
my $line_no = 0;
my $in_query = 0;
my $error = 0;

while (my $line = <STDIN>) {
    $line_no++;
    $line =~ s/\r?\n\z//;
    
    if (!$in_query) {
        if ($line eq '---') {
            $in_query = 1;
            next;
        }
        
        if ($line =~ /^\s*$/) {
            next;
        }
        
        if ($line =~ /^\s*[;#]/) {
            next;
        }
        
        my $trimmed = $line;
        $trimmed =~ s/^\s+//;
        $trimmed =~ s/\s+$//;
        
        if ($trimmed =~ /^\[(.*)\]$/) {
            my $name = $1;
            $name =~ s/^\s+//;
            $name =~ s/\s+$//;
            if ($name !~ /^[A-Za-z0-9_.\-]+$/) {
                print "ERR $line_no\n";
                $error = 1;
                last;
            }
            $current_section = $name;
            $sections{$name} = {} unless exists $sections{$name};
            next;
        }
        
        if ($trimmed =~ /=/) {
            if (!defined $current_section) {
                print "ERR $line_no\n";
                $error = 1;
                last;
            }
            my ($key, $val) = split(/=/, $trimmed, 2);
            $key =~ s/^\s+//;
            $key =~ s/\s+$//;
            $val =~ s/^\s+//;
            $val =~ s/\s+$//;
            if ($key !~ /^[A-Za-z0-9_.\-]+$/) {
                print "ERR $line_no\n";
                $error = 1;
                last;
            }
            $sections{$current_section}{$key} = $val;
            next;
        }
        
        print "ERR $line_no\n";
        $error = 1;
        last;
    }
    else {
        # query line
        my ($cmd, @rest) = split(/ /, $line);
        if ($cmd eq 'GET') {
            my ($sec, $key) = @rest;
            if (exists $sections{$sec} && exists $sections{$sec}{$key}) {
                print $sections{$sec}{$key}, "\n";
            } else {
                print "MISSING\n";
            }
        } elsif ($cmd eq 'KEYS') {
            my ($sec) = @rest;
            if (exists $sections{$sec}) {
                my @keys = sort keys %{$sections{$sec}};
                if (@keys) {
                    print join(' ', @keys), "\n";
                } else {
                    print "(none)\n";
                }
            } else {
                print "MISSING\n";
            }
        }
    }
}

exit 0;
