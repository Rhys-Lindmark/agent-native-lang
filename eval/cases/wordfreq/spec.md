Print the k most frequent words in a text.

Input: the first line is k (0 <= k <= 1000). The rest of stdin (possibly empty,
possibly many lines) is the text.

A word is a maximal run of characters in [a-z0-9] after converting ASCII letters
A-Z to lowercase; every other character (including apostrophes, non-ASCII letters
and punctuation) separates words. Print up to k lines `word count`, by count
descending, ties broken by the word in ascending byte order. If there are fewer
than k distinct words, print them all.
