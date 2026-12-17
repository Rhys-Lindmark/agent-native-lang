const readline = require('readline');

function main() {
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout,
        terminal: false
    });

    let k = null;
    const wordCounts = {};

    rl.on('line', (line) => {
        if (k === null) {
            // First line is k
            k = parseInt(line.trim(), 10);
            if (isNaN(k) || k < 0 || k > 1000) {
                process.stdout.write('ERR\n');
                process.exit(0);
            }
        } else {
            // Process the text lines
            const words = line.toLowerCase().match(/[a-z0-9]+/g) || [];
            for (const word of words) {
                wordCounts[word] = (wordCounts[word] || 0) + 1;
            }
        }
    });

    rl.on('close', () => {
        // Sort words by count descending, then by word ascending
        const sortedWords = Object.entries(wordCounts)
            .sort((a, b) => {
                if (b[1] !== a[1]) {
                    return b[1] - a[1];
                }
                return a[0].localeCompare(b[0]);
            });

        // Output up to k words
        const output = sortedWords.slice(0, k);
        for (const [word, count] of output) {
            process.stdout.write(`${word} ${count}\n`);
        }
    });
}

main();
