import sys

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        tokens = line.split()
        if len(tokens) != 3:
            print("ERR")
            continue

        F_str, T_str, D_str = tokens
        try:
            F = int(F_str)
            T = int(T_str)
        except ValueError:
            print("ERR")
            continue

        if not (2 <= F <= 36) or not (2 <= T <= 36):
            print("ERR")
            continue

        # Validate D and convert to a number
        D_digits = []
        for ch in D_str:
            if '0' <= ch <= '9':
                d = ord(ch) - ord('0')
            elif 'A' <= ch <= 'Z':
                d = ord(ch) - ord('A') + 10
            elif 'a' <= ch <= 'z':
                d = ord(ch) - ord('a') + 10
            else:
                d = -1
            if d < 0 or d >= F:
                D_digits = None
                break
            D_digits.append(d)

        if D_digits is None:
            print("ERR")
            continue

        # Convert D from base F to an integer
        val = 0
        for d in D_digits:
            val = val * F + d
            if val >= 2**64:
                break

        if val >= 2**64:
            print("OVERFLOW")
            continue

        # Convert val to base T
        if val == 0:
            print("0")
            continue

        digits = []
        n = val
        while n:
            r = n % T
            if r < 10:
                digits.append(chr(ord('0') + r))
            else:
                digits.append(chr(ord('a') + r - 10))
            n //= T

        print(''.join(reversed(digits)))

if __name__ == "__main__":
    main()
