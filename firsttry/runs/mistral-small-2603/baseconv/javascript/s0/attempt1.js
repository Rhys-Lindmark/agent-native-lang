#!/usr/bin/env node
'use strict';

const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

rl.on('line', (line) => {
  const tokens = line.trim().split(/\s+/);
  if (tokens.length !== 3) {
    console.log('ERR');
    return;
  }

  const [FStr, TStr, D] = tokens;

  // Check F and T are valid bases (2-36, decimal integers without sign or leading zeros)
  const F = parseInt(FStr, 10);
  const T = parseInt(TStr, 10);

  if (isNaN(F) || isNaN(T) ||
      FStr !== F.toString() || TStr !== T.toString() ||
      F < 2 || F > 36 || T < 2 || T > 36) {
    console.log('ERR');
    return;
  }

  // Check digits in D are valid for base F
  const validDigits = /^[0-9a-zA-Z]+$/;
  if (!validDigits.test(D)) {
    console.log('ERR');
    return;
  }

  // Map digits to their numeric values
  const digitToValue = {};
  for (let i = 0; i < 10; i++) {
    digitToValue[String(i)] = i;
  }
  for (let i = 10; i < 36; i++) {
    digitToValue[String.fromCharCode(87 + i)] = i; // 'a' -> 10, 'b' -> 11, ...
  }

  let value = 0n;
  const baseF = BigInt(F);

  for (const char of D) {
    const lowerChar = char.toLowerCase();
    const digitValue = digitToValue[lowerChar];
    if (digitValue === undefined || digitValue >= F) {
      console.log('ERR');
      return;
    }

    const current = BigInt(digitValue);
    value = value * baseF + current;

    // Early check for overflow (2^64 = 18446744073709551616)
    if (value > 0xFFFFFFFFFFFFFFFFn) {
      console.log('OVERFLOW');
      return;
    }
  }

  if (value === 0n) {
    console.log('0');
    return;
  }

  // Convert value to base T
  const baseT = BigInt(T);
  let result = '';
  let remaining = value;

  while (remaining > 0) {
    const digit = remaining % baseT;
    remaining = remaining / baseT;

    if (digit < 10) {
      result = String(digit) + result;
    } else {
      result = String.fromCharCode(87 + Number(digit)) + result;
    }
  }

  console.log(result);
});

rl.on('close', () => {
  process.exit(0);
});
