Word-wrap text to a width.

Input: the first line is the width W, a decimal integer from 1 to 200 with no
sign and no leading zero; otherwise print only `ERR`. The rest of the input is
text. A word is a maximal run of characters other than space and newline. A
paragraph is a run of lines that contain at least one word; paragraphs are
separated by one or more lines with no words (empty or only spaces).

Wrap each paragraph greedily: put each word on the current output line, after a
single space, if the line then stays at most W characters long; otherwise start a
new line with it. A word longer than W starts a new line (unless the current line
is empty) and is cut into pieces of exactly W characters, each on its own line;
the remainder (if any, shorter than W) begins the next line, and later words may
follow it on that line as usual.

Print the wrapped paragraphs with exactly one empty line between consecutive
paragraphs. Every printed line ends with a newline. If there are no words, print
nothing.
