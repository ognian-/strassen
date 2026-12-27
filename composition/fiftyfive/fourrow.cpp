// Extension of LIV longword.cpp to new leading indices, keeping its old prefix
// guard. All coefficients are built from Pascal addition. 256 bits suffice.
#include <cassert>
#include <cstdint>
#include <iostream>
using U = __uint128_t;
using I = __int128_t;
struct Wide {
  I hi = 0;
  U lo = 0;
  auto operator<=>(const Wide &b) const = default;
  Wide operator+(Wide b) const {
    return {hi + b.hi + (lo + b.lo < lo), lo + b.lo};
  }
  Wide operator-(Wide b) const { return {hi - b.hi - (lo < b.lo), lo - b.lo}; }
};
constexpr int N = 223;
using L = int64_t;
struct Key {
  Wide x;
  I y;
  L z, w;
  Key operator+(Key a) const { return {x + a.x, y + a.y, z + a.z, w + a.w}; }
  Key operator-(Key a) const { return {x - a.x, y - a.y, z - a.z, w - a.w}; }
};
Key A[N], S[N];
int bits(U v) {
  int x = 0;
  while (v) {
    ++x;
    v >>= 1;
  }
  return x;
}
Wide shift(I b, int x) {
  assert(x > 0 && x < 128);
  return {b >> (128 - x), U(b) << x};
}
Wide mag(Wide a) { return a.hi < 0 ? Wide{} - a : a; }
I mag(I a) { return a < 0 ? -a : a; }
struct Form {
  int a, b, c;
  Wide X;
  I Y, Z;
  bool ok(const Key &v) const {
    if (a > 0 && mag(v.x - shift(v.y, a)) > X)
      return false;
    if (b > 0 && mag(v.y - I(v.z) * (I(1) << b)) > Y)
      return false;
    if (c > 0 && mag(I(v.z) - I(v.w) * (I(1) << c)) > Z)
      return false;
    return true;
  }
  void build(int i, int p) {
    const auto &d = A[p];
    a = (d.x.hi ? 128 + bits(d.x.hi) : bits(d.x.lo)) - bits(d.y);
    b = bits(d.y) - bits(d.z);
    c = bits(d.z) - bits(d.w);
    assert(a <= 119 && b <= 66 && c <= 41);
    for (int j = 1; j <= i; ++j) {
      const auto &v = A[j];
      if (a > 0)
        X = X + mag(v.x - shift(v.y, a));
      if (b > 0)
        Y += mag(v.y - I(v.z) * (I(1) << b));
      if (c > 0)
        Z += mag(I(v.z) - I(v.w) * (I(1) << c));
    }
  }
};
Form tests[N][3]{};
int64_t nodes;
bool visit(int i, Key v) {
  ++nodes;
  const auto &t = S[i];
  if (mag(v.x) > t.x || mag(v.y) > t.y || mag(v.z) > t.z || mag(v.w) > t.w)
    return false;
  if (i < 89)
    return true;
  for (auto &q : tests[i])
    if (!q.ok(v))
      return false;
  return visit(i - 1, v - A[i]) || visit(i - 1, v + A[i]) || visit(i - 1, v);
}
int main() {
  Wide C[90]{};
  C[0] = {0, 1};
  for (int i = 1; i < N; ++i) {
    for (int j = 89; j > 0; --j)
      C[j] = C[j] + C[j - 1];
    A[i] = {C[89], I(C[26].lo), L(C[9].lo), L(C[3].lo)};
    S[i] = S[i - 1] + A[i];
    if (i >= 89) {
      tests[i][0].build(i, i);
      tests[i][1].build(i, i - 2);
      tests[i][2].build(i, i - 6);
      if (i >= 220)
        std::cout << i << " " << bits(U(S[i].z)) << " " << bits(U(S[i].w))
                  << " ";
      if (i < 220)
        continue;
      nodes = 0;
      if (visit(i - 1, A[i]))
        return 1;
      std::cout << nodes << std::endl;
    }
  }
}
