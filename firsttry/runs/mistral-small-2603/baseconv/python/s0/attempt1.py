import sys
import string

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) != 3:
            print("ERR")
            continue

        f_str, t_str, d = parts
        try:
            f = int(f_str)
            t = int(t_str)
        except ValueError:
            print("ERR")
            continue

        if not (2 <= f <= 36) or not (2 <= t <= 36):
            print("ERR")
            continue

        # Validate D: must be one or more digits valid in base F
        if not d:
            print("ERR")
            continue

        # Create a string of valid digits for base f
        valid_digits = string.digits + string.ascii_letters[:f-10]
        d_lower = d.lower()
        for ch in d_lower:
            if ch not in valid_digits:
                print("ERR")
                break
        else:  # No break, all digits valid
            try:
                # Convert D from base F to integer
                num = int(d, f)
            except ValueError:
                # This shouldn't happen because we validated digits, but just in case
                print("ERR")
                continue

            # Check for overflow
            if num >= (1 << 64):
                print("OVERFLOW")
            else:
                # Convert to base T
                if num == 0:
                    print("0")
                else:
                    digits = []
                    n = num
                    while n:
                        n, r = divmod(n, t)
                        digits.append(string.digits[r] if r < 10 else string.ascii_lowercase[r-10])
                    print(''.join(reversed(digits)))
            continue
        # If we broke out of the for-else, we already printed ERR
        continue

if __name__ == "__main__":
    main()
