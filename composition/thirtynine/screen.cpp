// Seven active variables, at most two products. Match two parts of
// each polynomial by fingerprints of the edge-restricted truth tables.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#ifdef __AVX2__
#include <immintrin.h>
#endif
using namespace std;
using U = uint64_t;
struct Sig {
  array<unsigned char, 480> a{};
};
Sig operator^(Sig a, const Sig &b) {
  for (int j = 0; j < 480; j++)
    a.a[j] ^= b.a[j];
  return a;
}
struct Term {
  U mask;
  Sig sig;
};
struct Tail {
  U mask, low;
  Sig sig;
};
struct Partial {
  U linear, quadratic, other, used, low;
  Sig sig;
};
unsigned cuts[160], goal;
bool possible(const Sig &a, const Sig &b) {
#ifdef __AVX2__
  __m256i dif[5];
  unsigned hit[5];
  auto zero = _mm256_setzero_si256();
  auto one = _mm256_set1_epi8(-1);
  unsigned vote = 0;
  for (int j = 0; j < 5; j++) {
    dif[j] =
        _mm256_xor_si256(_mm256_loadu_si256((const __m256i *)&a.a[32 * j]),
                         _mm256_loadu_si256((const __m256i *)&b.a[32 * j]));
    hit[j] = _mm256_movemask_epi8(_mm256_cmpeq_epi8(dif[j], one));
  }
  for (int j = 0; j < 5; j++)
    for (unsigned m = hit[j]; m; m &= m - 1)
      vote |= cuts[32 * j + countr_zero(m)];
  if (vote != goal)
    return false;
  vote = 0;
  for (int j = 0; j < 5; j++) {
    unsigned m = _mm256_movemask_epi8(_mm256_cmpeq_epi8(dif[j], zero));
    for (; m; m &= m - 1)
      vote |= cuts[32 * j + countr_zero(m)];
    if (vote == goal)
      break;
  }
  if (vote != goal)
    return false;
  unsigned x = 0, y = 0;
  for (int j = 0; j < 5; j++) {
    auto hi = zero, lo = one;
    for (int k = 0; k < 480; k += 160) {
      auto z = _mm256_xor_si256(
          _mm256_loadu_si256((const __m256i *)&a.a[32 * j + k]),
          _mm256_loadu_si256((const __m256i *)&b.a[32 * j + k]));
      hi = _mm256_or_si256(hi, z);
      lo = _mm256_and_si256(lo, z);
    }
    for (unsigned m = _mm256_movemask_epi8(_mm256_cmpeq_epi8(lo, one)); m;
         m &= m - 1)
      x |= cuts[32 * j + countr_zero(m)];
    for (unsigned m = _mm256_movemask_epi8(_mm256_cmpeq_epi8(hi, zero)); m;
         m &= m - 1)
      y |= cuts[32 * j + countr_zero(m)];
  }
  return x == goal && y == goal;
#else
  unsigned x = 0, y = 0;
  for (int j = 0; j < 160; j++) {
    unsigned z = 0;
    for (int k = 0; k < 480; k += 160)
      z = z * 256 + (a.a[j + k] ^ b.a[j + k]);
    if (z == 16777215)
      x |= cuts[j];
    if (z == 0)
      y |= cuts[j];
  }
  return x == goal && y == goal;
#endif
}
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m, k;
  cin >> n >> m >> k;
  assert(n <= 160 && k < 32);
  goal = (1u << k) - 1;
  for (int i = 0; i < n; i++)
    cin >> cuts[i];
  vector<Term> single, pairs;
  for (int i = 0; i < m; i++) {
    Term t;
    cin >> t.mask;
    for (int j = 0; j < n; j++) {
      int x;
      cin >> x;
      for (int h = 0; h < 3; h++)
        t.sig.a[j + 160 * h] = (x >> (8 * h)) & 255;
    }
    (popcount(t.mask) == 1 ? single : pairs).push_back(t);
  }
  vector<Tail> tails;
  for (auto a : single)
    for (auto b : single)
      if (a.mask < b.mask)
        for (auto c : single)
          if (c.mask > b.mask)
            tails.push_back(
                {a.mask | b.mask | c.mask, a.mask, a.sig ^ b.sig ^ c.sig});
  // Put the first 4-q mandatory singletons in the head where q is
  // the number of variables represented by the two products.
  pairs.insert(pairs.begin(), Term{});
  unsigned long long examined = 0;
#pragma omp parallel for schedule(dynamic) reduction(+ : examined)
  for (int i = 0; i < (int)pairs.size(); i++) {
    vector<Partial> jobs;
    for (int j = 0; j < max(1, i); j++) {
      auto a = pairs[i], b = pairs[j];
      U used = a.mask | b.mask;
      auto visit = [&](auto &&rec, Partial p) -> void {
        if (popcount(p.used) < 4) {
          for (auto x : single)
            if (x.mask > p.low && !(x.mask & p.used))
              rec(rec, {p.linear | x.mask, p.quadratic, p.other,
                        p.used | x.mask, x.mask, p.sig ^ x.sig});
        } else
          jobs.push_back(p);
      };
      for (U t = used;; t = (t - 1) & used) {
        Sig s = a.sig ^ b.sig;
        for (auto x : single)
          if (t & x.mask)
            s = s ^ x.sig;
        visit(visit, {t, a.mask, b.mask, used, 0, s});
        if (!t)
          break;
      }
    }
    vector<array<U, 3>> answers;
    // Keep a tile of suffixes in L1.
    for (unsigned base = 0; base < tails.size(); base += 48)
      for (auto &a : jobs)
        for (unsigned j = base; j < min<unsigned>(base + 48, tails.size());
             j++) {
          auto &b = tails[j];
          if (a.low >= b.low || (a.used & b.mask))
            continue;
          ++examined;
          if (possible(a.sig, b.sig))
            answers.push_back({a.linear | b.mask, a.quadratic, a.other});
        }
#pragma omp critical
    for (auto &r : answers)
      cout << r[0] << " " << r[1] << " " << r[2] << "\n";
  }
  cout << "0 0 " << examined << endl;
}
