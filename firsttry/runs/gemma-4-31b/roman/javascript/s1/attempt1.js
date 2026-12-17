const readline = require('readline');

const rl = readline.createInterface({
    input: process.stdin,
    terminal: false
});

const ROMAN_MAP = [
    { val: 1000, sym: 'M' },
    { val: 900, sym: 'CM' },
    { val: 500, sym: 'D' },
    { val: 400, sym: 'CD' },
    { val: 100, sym: 'C' },
    { val: 90, sym: 'XC' },
    { val: 50, sym: 'L' },
    { val: 40, sym: 'XL' },
    { val: 10, sym: 'X' },
    { val: 9, sym: 'IX' },
    { val: 5, sym: 'V' },
    { val: 4, sym: 'IV' },
    { val: 1, sym: 'I' }
];

function toRoman(num) {
    if (num < 1 || num > 3999) return null;
    let res = '';
    let n = num;
    for (const item of ROMAN_MAP) {
        while (n >= item.val) {
            res += item.sym;
            n -= item.val;
        }
    }
    return res;
}

function fromRoman(s) {
    // Validate canonical form using a regex
    // ^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$
    const canonicalRegex = /^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$/;
    if (!canonicalRegex.test(s) || s === '') return null;

    let val = 0;
    let i = 0;
    const map = { 'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000 };
    
    while (i < s.length) {
        const current = map[s[i]];
        const next = map[s[i + 1]];
        if (next && next > current) {
            val += (next - current);
            i += 2;
        } else {
            val += current;
            i++;
        }
    }
    return (val >= 1 && val <= 3999) ? val : null;
}

rl.on('line', (line) => {
    const trimmed = line.trim();
    if (!trimmed) return;

    const parts = trimmed.split(/\s+/);
    const cmd = parts[0];

    if (cmd === 'toroman') {
        const nStr = parts[1];
        // Validate integer: no sign, no leading zero (unless just '0'), only digits
        if (nStr === undefined || !/^\d+$/.test(nStr) || (nStr.length > 1 && nStr[0] === '0')) {
            console.log('ERR');
        } else {
            const n = parseInt(nStr, 10);
            const res = toRoman(n);
            console.log(res === null ? 'ERR' : res);
        }
    } else if (cmd === 'fromroman') {
        const s = parts[1];
        if (s === undefined) {
            console.log('ERR');
        } else {
            const res = fromRoman(s);
            console.log(res === null ? 'ERR' : res);
        }
    } else if (cmd === 'add') {
        const s = parts[1];
        const t = parts[2];
        if (s === undefined || t === undefined) {
            console.log('ERR');
        } else {
            const valS = fromRoman(s);
            const valT = fromRoman(t);
            if (valS === null || valT === null) {
                console.log('ERR');
            } else {
                const sum = valS + valT;
                const res = toRoman(sum);
                console.log(res === null ? 'ERR' : res);
            }
        }
    } else {
        console.log('ERR');
    }
});
