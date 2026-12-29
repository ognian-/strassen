// Three simultaneous substitutions, signed unit test over Z / 2^60.
// The first two entrants and the last deletion may be prescribed.
#include <cstdint>
#include <cstdio>
#include <vector>
#ifdef __AVX2__
#include <immintrin.h>
#endif
using u64 = uint64_t;
using U = unsigned;
constexpr u64 mask = (1ULL << 60) - 1;
int main() {
  int n, m, rows, cols;
  u64 d;
  if (fread(&n, 4, 1, stdin) != 1 || fread(&m, 4, 1, stdin) != 1 ||
      fread(&rows, 4, 1, stdin) != 1 || fread(&cols, 4, 1, stdin) != 1 ||
      fread(&d, 8, 1, stdin) != 1 || !(d & 1) || m < 3 || n < 3 ||
      rows < 0 || rows > 3 || cols < 0 || cols > 3)
    return 2;
  std::vector<u64> a(n * m);
  if (fread(a.data(), 8, a.size(), stdin) != a.size())
    return 3;
  u64 z = 1, count = 0, triples = 0, pairs = 0;
  for (int k = 0; k < 6; k++)
    z *= 2 - z * d;
  if (z * d != 1)
    return 4;
  z *= z;
  int stride = (m + 63) & ~63;
  std::vector<uint16_t> low(n * stride), high(n * stride);
  for (int i = 0; i < n; ++i)
    for (int j = 0; j < m; ++j) {
      low[i * stride + j] = a[i * m + j] * z;
      high[i * stride + j] = a[i * m + j];
    }
  for (int i = 0; i < (rows ? 1 : n - 2); ++i)
    for (int j = i + 1; j < (rows > 1 ? 2 : n - 1); ++j)
      for (int k = j + 1; k < (rows > 2 ? 3 : n); ++k) {
        auto A = low.data() + i * stride, B = high.data() + j * stride,
             C = high.data() + k * stride;
        ++triples;
        for (int r = cols ? m - 1 : 2; r < m; ++r) {
          if (!((A[r] | B[r] | C[r]) & 1))
            continue;
          for (int h = cols >= 2 ? r - 1 : 1; h < r; ++h) {
            U x = U(B[h]) * C[r] - U(C[h]) * B[r];
            U y = U(C[h]) * A[r] - U(A[h]) * C[r];
            U w = U(A[h]) * B[r] - U(B[h]) * A[r];
            if (!((x | y | w) & 1))
              continue;
            ++pairs;
            auto check = [&](int t) {
              if (t >= h)
                return;
              count++;
              auto a0 = a.data() + i * m, a1 = a.data() + j * m,
                   a2 = a.data() + k * m;
              u64 u = (a0[t] * (a1[h] * a2[r] - a2[h] * a1[r]) +
                       a1[t] * (a2[h] * a0[r] - a0[h] * a2[r]) +
                       a2[t] * (a0[h] * a1[r] - a1[h] * a0[r])) * z;
              if (!((u - 1) & mask) || !((u + 1) & mask))
                printf("%d %d %d %d %d %d\n", i, j, k, t, h, r);
            };
            if (cols >= 3) {
              int t = h - 1;
              uint16_t u = x * A[t] + y * B[t] + w * C[t];
              if (u == 1 || u == 65535)
                check(t);
              continue;
            }
#ifdef __AVX2__
            __m256i X = _mm256_set1_epi16(x), Y = _mm256_set1_epi16(y),
                    W = _mm256_set1_epi16(w);
            for (int l = 0; l < h; l += 64) {
              __m256i hit[4];
              for (int q = 0; q < 4; ++q) {
                int v = l + 16 * q;
                auto aa = _mm256_loadu_si256((__m256i *)(A + v));
                auto bb = _mm256_loadu_si256((__m256i *)(B + v));
                auto cc = _mm256_loadu_si256((__m256i *)(C + v));
                auto s = _mm256_add_epi16(
                    _mm256_add_epi16(_mm256_mullo_epi16(aa, X),
                                     _mm256_mullo_epi16(bb, Y)),
                    _mm256_mullo_epi16(cc, W));
                hit[q] = _mm256_cmpeq_epi16(_mm256_abs_epi16(s),
                                             _mm256_set1_epi16(1));
              }
              auto s0 = _mm256_or_si256(hit[0], hit[1]);
              auto s1 = _mm256_or_si256(hit[2], hit[3]);
              if (__builtin_expect(_mm256_movemask_epi8(_mm256_or_si256(s0, s1)), 0))
                for (int q = 0; q < 4; ++q)
                  for (U bits = _mm256_movemask_epi8(hit[q]) & 0x55555555;
                       bits; bits &= bits - 1)
                    check(l + 16 * q + __builtin_ctz(bits) / 2);
            }
#else
            for (int t = 0; t < h; ++t) {
              uint16_t u = x * A[t] + y * B[t] + w * C[t];
              if (u == 1 || u == 65535)
                check(t);
            }
#endif
          }
        }
      }
  printf("%llu %llu %llu\n", (unsigned long long)triples,
         (unsigned long long)pairs, (unsigned long long)count);
}
