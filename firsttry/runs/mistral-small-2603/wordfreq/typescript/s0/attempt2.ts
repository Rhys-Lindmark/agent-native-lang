import { stdin, stdout } from 'node:process';

async function main() {
    const k = parseInt((await new Promise<string>((resolve) => {
        const chunks: Uint8Array[] = [];
        stdin.once('data', (chunk) => {
            chunks.push(chunk);
            stdin.pause();
            resolve(Buffer.concat(chunks).toString('utf8').trim());
        });
    })), 10);

    if (isNaN(k) || k < 0 || k > 1000) {
        stdout.write('ERR\n');
        process.exit(0);
    }

    const text = await new Promise<string>((resolve) => {
        const chunks: Uint8Array[] = [];
        stdin.on('data', (chunk) => chunks.push(chunk));
        stdin.on('end', () => resolve(Buffer.concat(chunks).toString('utf8')));
    });

    const counts = new Map<string, number>();
    let i = 0;
    while (i < text.length) {
        while (i < text.length && !/[a-z0-9]/i.test(text[i])) i++;
        const start = i;
        while (i < text.length && /[a-z0-9]/i.test(text[i])) i++;
        if (start === i) continue;
        const word = text.slice(start, i).toLowerCase();
        counts.set(word, (counts.get(word) || 0) + 1);
    }

    const sorted = [...counts.entries()].sort(([a, ac], [b, bc]) =>
        bc !== ac ? bc - ac : a < b ? -1 : 1
    );

    for (let i = 0; i < Math.min(k, sorted.length); i++) {
        stdout.write(`${sorted[i][0]} ${sorted[i][1]}\n`);
    }
}

main().catch(() => process.exit(0));
