import sys, re
from datetime import date

DRE = re.compile(r'([0-9]{4})-([0-9]{2})-([0-9]{2})\Z')
NRE = re.compile(r'-?[0-9]+\Z')
NAMES = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
MAXO = date(9999, 12, 31).toordinal()

def pd(s):
    m = DRE.match(s)
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3))).toordinal()
    except ValueError:
        return None

def fmt(o):
    d = date.fromordinal(o)
    return "%04d-%02d-%02d" % (d.year, d.month, d.day)

def q(line):
    t = line.split(' ')
    if len(t) != 2 and len(t) != 3:
        return "ERR"
    if len(t) == 2:
        if t[0] != 'weekday':
            return "ERR"
        o = pd(t[1])
        return "ERR" if o is None else NAMES[(o - 1) % 7]
    a = pd(t[0])
    if a is None:
        return "ERR"
    if t[1] == '+':
        if not NRE.match(t[2]):
            return "ERR"
        r = a + int(t[2])
        return fmt(r) if 1 <= r <= MAXO else "ERR"
    if t[1] == '-':
        b = pd(t[2])
        return "ERR" if b is None else str(a - b)
    return "ERR"

out = []
for line in sys.stdin.read().split('\n'):
    line = line.rstrip('\r')
    if line.strip() == '':
        continue
    out.append(q(line))
if out:
    print('\n'.join(out))
