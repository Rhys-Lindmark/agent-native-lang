const { stdin, stdout } = process;
let data = '';

stdin.on('data', (chunk) => {
    data += chunk;
});

stdin.on('end', () => {
    try {
        const lines = data.split(/\r?\n/);
        if (lines.length === 0) {
            stdout.write('');
            process.exit(0);
        }

        const k = parseInt(lines[0].trim(), 10);
        if (isNaN(k) || k < 0 || k > 1000) {
            stdout.write('ERR\n');
            process.exit(0);
        }

        const text = lines.slice(1).join('\n');
        const words = text.toLowerCase().match(/[a-z0-9]+/g) || [];

        const freq = {};
        for (const word of words) {
            freq[word] = (freq[word] || 0) + 1;
        }

        const sorted = Object.entries(freq)
            .sort(([aWord, aCount], [bWord, bCount]) => {
                if (aCount !== bCount) {
                    return bCount - aCount;
                }
                return aWord.localeCompare(bWord);
            })
            .slice(0, k);

        for (const [word, count] of sorted) {
            stdout.write(`${word} ${count}\n`);
        }
    } catch (err) {
        stdout.write('ERR\n');
        process.exit(0);
    }
    process.exit(0);
});

stdin.on('error', () => {
    stdout.write('ERR\n');
    process.exit(0);
});
