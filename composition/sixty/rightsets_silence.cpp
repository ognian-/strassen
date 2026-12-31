#include <algorithm>
#include <array>
#include <bit>
#include <cstdio>
#include <vector>
using namespace std;
using U = unsigned long long;
struct bitmask {
  U a, b, c;
  bitmask operator&(bitmask x) { return {a & x.a, b & x.b, c & x.c}; }
  void flip(int i) {
    if (i < 64)
      a ^= 1ull << i;
    else if (i < 128)
      b ^= 1ull << (i - 64);
    else
      c ^= 1ull << (i - 128);
  }
  int first() {
    return a ? countr_zero(a) : b ? 64 + countr_zero(b) : 128 + countr_zero(c);
  }
  int count() { return popcount(a) + popcount(b) + popcount(c); }
};
int n, m, C, H, W[58], I[144], X[144], P[144], D[144], plan[10], rem[10],
    deny[10];
U mask[144], paid;
bitmask cuts[58], all;
long long visits = 0, covers = 0;
bool path(int alive, int bank, int k, bool lost) {
  int q = popcount((unsigned)alive);
  if (q <= 1)
    return true;
  if (k <= !lost)
    return false;
  int cap = 1 << (k - !lost);
  if (q > cap)
    return false;
  for (unsigned A = bank; A; A &= A - 1) {
    int i = countr_zero(A);
    int x = alive & X[plan[i]];
    int z = popcount((unsigned)x);
    if (z == 0 || z == q || max(z, q - z) > cap / 2)
      continue;
    int tail = bank & ~deny[i];
    if (path(alive ^ x, tail, k - 1, lost) && path(x, tail, k - 1, lost) &&
        (lost || path(alive, tail, k - 1, true)))
      return true;
  }
  return false;
}
bool visit(U a, U b, bitmask bank, int k, int slack) {
  ++visits;
  if (!b) {
    if (k) {
      while (bank.count()) {
        int j = bank.first();
        bank.flip(j);
        plan[m - k] = j;
        if (visit(a, b, bank, k - 1, slack))
          return true;
      }
      return false;
    }
    ++covers;
    for (int j = 0; j < m; j++) {
      deny[j] = 0;
      for (int u = 0; u < m; u++)
        if (P[plan[u]] == P[plan[j]])
          deny[j] |= 1 << u;
    }
    return path(H, (1 << m) - 1, 4, false) &&
           path(65535 ^ H, (1 << m) - 1, 4, false);
  }
  if (!k || (k < 2 && a))
    return false;
  if (k <= 2)
    for (U bits = (k == 2 ? a : b); bits; bits &= bits - 1)
      bank = bank & cuts[countr_zero(bits)];
  bitmask best = {};
  int few = 145;
  for (U bits = a ? a : b; bits; bits &= bits - 1) {
    bitmask v = bank & cuts[countr_zero(bits)];
    int t = v.count();
    if (t < few) {
      few = t;
      best = v;
    }
  }
  if (few < 1 + !!a)
    return false;
  for (int u = 0; u < few; u++) {
    int j = best.first();
    best.flip(j);
    bank.flip(j);
    int r = slack - D[j];
    if (r < 0)
      break;
    U z = mask[j];
    for (U bits = z & ~b & paid; bits; bits &= bits - 1)
      r -= W[countr_zero(bits)];
    plan[m - k] = j;
    if (r >= 0 && visit(a & ~z, a | (b & ~z), bank, k - 1, r))
      return true;
  }
  return false;
}
int main() {
  scanf("%d%d%d%d", &n, &m, &C, &H);
  for (int j = 0; j < 58; j++) {
    scanf("%d", &W[j]);
    if (W[j])
      paid |= 1ull << j;
  }
  for (int j = 0; j < n; j++) {
    scanf("%d%d%llu%d%d", &I[j], &D[j], &mask[j], &P[j], &X[j]);
    all.flip(j);
    for (int u = 0; u < 58; u++)
      if (mask[j] >> u & 1)
        cuts[u].flip(j);
  }
  bool ok = visit((1ull << 58) - 1, (1ull << 58) - 1, all, m, C);
  printf("%lld %lld %d\n", visits, covers, ok);
  if (ok)
    for (int j = 0; j < m; j++)
      printf("%d ", I[plan[j]]);
}
