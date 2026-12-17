"use strict";

const fs = require('fs');

/**
 * Converts an integer to a Roman numeral.
 * @param {number} num 
 * @returns {string}
 */
function toRoman(num) {
    if (num < 1 || num > 3999) return null;
    const lookup = [
        { v: 1000, s: 'M' },
        { v: 900, s: 'CM' },
        { v: 500, s: 'D' },
        { v: 400, s: 'CD' },
        { v: 100, s: 'C' },
        { v: 90, s: 'XC' },
        { v: 50, s: 'L' },
        { v: 40, s: 'XL' },
        { v: 10, s: 'X' },
        { v: 9, s: 'IX' },
        { v: 5, s: 'V' },
        { v: 4, s: 'IV' },
        { v: 1, s: 'I' }
    ];
    let res = "";
    for (const pair of lookup) {
        while (num >= pair.v) {
            res += pair.s;
            num -= pair.v;
        }
    }
    return res;
}

/**
 * Converts a Roman numeral to an integer.
 * Validates that the numeral is canonical.
 * @param {string} s 
 * @returns {number|null}
 */
function fromRoman(s) {
    // Check for valid characters and basic constraints
    if (!/^[IVXLCDM]+$/.test(s)) return null;

    const map = { 'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000 };
    let total = 0;
    for (let i = 0; i < s.length; i++) {
        const current = map[s[i]];
        const next = map[s[i + 1]] || 0;
        if (next > current) {
            total += (next - current);
            i++;
        } else {
            total += current;
        }
    }

    // To ensure it is "canonical", we convert the result back to Roman 
    // and check if it matches the input string exactly.
    if (total < 1 || total > 3999) return null;
    const canonical = toRoman(total);
    return (canonical === s) ? total : null;
}

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    for (const line of lines) {
        const trimmed = line.trim();
        if (!trimmed) continue;

        const parts = trimmed.split(' ');
        const cmd = parts[0];
        const arg1 = parts[1];
        const arg2 = parts[2];

        if (cmd === 'toroman') {
            // Validate decimal integer: no sign, no leading zero (unless it's just '0')
            if (!/^\d+$/.test(arg1)) {
                console.log('ERR');
            } else if (arg1.length > 1 && arg1[0] === '0') {
                console.log('ERR');
            } else {
                const n = parseInt(arg1, 10);
                const res = toRoman(n);
                console.log(res ? res : 'ERR');
            }
        } else if (cmd === 'fromroman') {
            const val = fromRoman(arg1);
            console.log(val !== null ? val : 'ERR');
        } else if (cmd === 'add') {
            const v1 = fromRoman(arg1);
            const v2 = fromRoman(arg2);
            if (v1 === null || v2 === null) {
                console.log('ERR');
            } else {
                const sum = v1 + v2;
                const res = toRoman(sum);
                console.log(res ? res : 'ERR');
            }
        } else {
            console.log('ERR');
        }
    }
}

solve();
