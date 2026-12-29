// Sweep the ternary and binary relation spaces on the projected physical menu.
#include <cassert>
#include <cstdint>
#include <iostream>

using W = uint64_t;
struct T {
  W a{}, b{};
  T neg() const { return {b, a}; }
  T plus(T t) const {
    W x = ~(a | b), y = ~(t.a | t.b);
    return {(x & t.a) | (a & y) | (b & t.b), (x & t.b) | (b & y) | (a & t.a)};
  }
};
W v[39], rel[25];
T t[39];
int parity(int d) { return d & 1; }

bool two(W w) {
  W base[14]{};
  for (; w; w &= w - 1) {
    W a = v[__builtin_ctzll(w)];
    while (a) {
      int k = __builtin_ctzll(a);
      if (!base[k]) {
        base[k] = a;
        break;
      }
      a ^= base[k];
    }
    if (!a && (w & (w - 1)))
      return false;
  }
  return true;
}

bool three(W w) {
  T base[14]{};
  W keys[14]{};
  int j = 0;
  for (; w; w &= w - 1) {
    T a = t[__builtin_ctzll(w)];
    W z = W(1) << j;
    // Two parallel bit fields for row coefficients.
    while (a.a | a.b) {
      int k = __builtin_ctzll(a.a | a.b);
      if ((a.b >> k) & 1) {
        a = a.neg();
        z = (z << 32) | (z >> 32);
      }
      if (!base[k].a) {
        base[k] = a;
        keys[k] = z;
        break;
      }
      a = a.plus(base[k].neg());
      T b = T{z & 65535, z >> 32}.plus(T{keys[k] >> 32, keys[k] & 65535});
      z = b.a | (b.b << 32);
    }
    if (!(a.a | a.b))
      return j == 14 && ((z >> 32) | (z & 65535)) == 32767;
    ++j;
  }
  return false;
}

int main() {
  W base[14]{}, ids[14]{};
  int r = 0;
  for (int i = 0; i < 39; i++) {
    for (int j = 0; j < 14; j++) {
      int x;
      std::cin >> x;
      v[i] |= W(parity(x)) << j;
      t[i].a |= W(x % 3 == 1) << j;
      t[i].b |= W(x % 3 == 2) << j;
    }
    W h = v[i], z = W(1) << i;
    while (h) {
      int k = __builtin_ctzll(h);
      if (!base[k]) {
        base[k] = h;
        ids[k] = z;
        break;
      }
      h ^= base[k];
      z ^= ids[k];
    }
    if (!h) {
      assert(r < 25);
      rel[r++] = z;
    }
  }
  assert(std::cin && r == 25);
  W w = 0;
  int count = 0, y = 0, z = 0;
  for (int g = 1; g < (1 << 25); g++) {
    w ^= rel[__builtin_ctz(g)];
    if (__builtin_popcountll(w) != 15)
      continue;
    count++;
    if (!two(w))
      continue;
    y++;
    if (!three(w))
      continue;
    z++;
    std::cout << "candidate " << w << '\n';
  }
  std::cout << "end " << count << ' ' << y << ' ' << z << '\n';
}
