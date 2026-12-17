import { createInterface } from 'node:readline/promises';
import { stdin, stdout } from 'node:process';

const rl = createInterface({ input: stdin, output: stdout });

interface SemVer {
  major: bigint;
  minor: bigint;
  patch: bigint;
  prerelease?: Prerelease;
  build?: string;
}

interface Prerelease {
  identifiers: Array<string | bigint>;
}

function parseIdentifier(id: string): string | bigint {
  if (/^\d+$/.test(id)) {
    if (id.length > 1 && id[0] === '0') {
      throw new Error('leading zero');
    }
    return BigInt(id);
  }
  return id;
}

function parsePrerelease(pr: string): Prerelease {
  if (pr === '') throw new Error('empty prerelease');
  const identifiers = pr.split('.').map(parseIdentifier);
  return { identifiers };
}

function parseBuild(build: string): string {
  if (build === '') throw new Error('empty build');
  return build;
}

function parseVersion(line: string): SemVer | null {
  const m = line.match(/^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+([0-9A-Za-z-.-]*))?$/);
  if (!m) return null;
  const [, majorStr, minorStr, patchStr, prereleaseStr, buildStr] = m;
  const major = BigInt(majorStr);
  const minor = BigInt(minorStr);
  const patch = BigInt(patchStr);
  if (majorStr !== major.toString() || minorStr !== minor.toString() || patchStr !== patch.toString()) {
    return null;
  }
  let prerelease: Prerelease | undefined;
  if (prereleaseStr) {
    try {
      prerelease = parsePrerelease(prereleaseStr);
    } catch {
      return null;
    }
  }
  let build: string | undefined;
  if (buildStr) {
    try {
      build = parseBuild(buildStr);
    } catch {
      return null;
    }
  }
  return { major, minor, patch, prerelease, build };
}

function comparePrerelease(a: Prerelease | undefined, b: Prerelease | undefined): number {
  if (!a && !b) return 0;
  if (!a) return 1;
  if (!b) return -1;
  const len = Math.min(a.identifiers.length, b.identifiers.length);
  for (let i = 0; i < len; i++) {
    const x = a.identifiers[i];
    const y = b.identifiers[i];
    if (typeof x === 'bigint' && typeof y === 'bigint') {
      if (x < y) return -1;
      if (x > y) return 1;
    } else if (typeof x === 'bigint') {
      return -1;
    } else if (typeof y === 'bigint') {
      return 1;
    } else {
      if (x < y) return -1;
      if (x > y) return 1;
    }
  }
  return a.identifiers.length - b.identifiers.length;
}

function compareVersion(a: SemVer, b: SemVer): number {
  if (a.major !== b.major) return a.major < b.major ? -1 : 1;
  if (a.minor !== b.minor) return a.minor < b.minor ? -1 : 1;
  if (a.patch !== b.patch) return a.patch < b.patch ? -1 : 1;
  return comparePrerelease(a.prerelease, b.prerelease);
}

async function main(): Promise<void> {
  const lines: string[] = [];
  let invalidCount = 0;
  for await (const line of rl) {
    const trimmed = line.trimEnd();
    if (trimmed === '') continue;
    lines.push(trimmed);
  }
  rl.close();

  const parsed: Array<{ line: string; version: SemVer | null }> = lines.map(line => ({ line, version: parseVersion(line) }));

  const valid = parsed.filter(({ version }) => version !== null);
  invalidCount = parsed.length - valid.length;

  valid.sort(({ version: a }, { version: b }) => compareVersion(a!, b!));

  for (const { line } of valid) {
    console.log(line);
  }
  if (invalidCount > 0) {
    console.log(`invalid ${invalidCount}`);
  }
}

main().catch(err => {
  console.error('ERR');
  process.exit(0);
});
