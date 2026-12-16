Simulate a least-recently-used (LRU) cache.

Input: first line is the capacity C (0 <= C <= 100000). Each following line is
`GET k` or `PUT k v` (k and v are tokens without spaces).

- `GET k`: print the value stored for k, or `-1` if k is not cached. A hit makes k
  the most recently used.
- `PUT k v`: store v for k (overwriting any old value) and make k the most recently
  used. If the cache now holds more than C keys, evict the least recently used key.
  PUT prints nothing. With C = 0 nothing is ever stored.
