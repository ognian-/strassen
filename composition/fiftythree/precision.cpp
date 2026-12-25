// Positive trial vectors and exact extreme ratios for the guarded strip graph.
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Wide = unsigned __int128;
using I = uint64_t;
int main() {
  int scale, mem, rounds, guard, inner;
  while (cin >> scale >> mem >> rounds >> guard >> inner) {
    const int L = 1 << mem;
    const int A = (guard - 1) * scale + 1;
    const int pitch = A + 8;
    const size_t size = size_t(pitch) * L;
    vector<I> w(2 * L);
    for (auto &t : w) {
      cin >> t;
      assert(t && t <= (1ULL << 30));
    }
    vector<int> even(A), odd(A);
    for (int i = 0; i < A; ++i) {
      even[i] = min(A, 2 * i + scale);
      odd[i] = (2 * i + 2 * inner) / 3;
    }
    vector<I> v(size), u(size);
    for (int j = 0; j < L; ++j)
      fill_n(v.data() + j * pitch, A, 1ULL << 38);
    for (int r = 0; r < rounds; ++r) {
      I high = 0;
// The power iteration is a source of positive proposals only.
// Products can occupy 71 bits. A fixed scale of 2**30 and
// occasional rescaling avoid low entries from rounding down.
#pragma omp parallel for reduction(max : high) num_threads(4) schedule(static)
      for (int j = 0; j < L; ++j) {
        auto p0 = v.data() + (j / 2) * pitch;
        auto p1 = p0 + (L / 2) * pitch;
        auto dest = u.data() + j * pitch;
        const I a = w[j], b = w[j + L];
        I hi = 0;
        for (int i = 0; i < A; ++i) {
          I t = I((Wide(p0[even[i]]) * a + Wide(p1[odd[i]]) * b) >> 30);
          dest[i] = max<I>(1, t);
          hi = max(hi, t);
        }
        high = max(high, hi);
      }
      assert(high > 0 && high < (1ULL << 44));
      if (high < (1ULL << 38) || high >= (1ULL << 42)) {
        const int b = bit_width(high);
#pragma omp parallel for num_threads(4) schedule(static)
        for (size_t i = 0; i < size; ++i)
          u[i] = b <= 40 ? u[i] << (40 - b) : u[i] >> (b - 40);
      }
      swap(u, v);
    }
    // Vector entries are below 2^42, so form all row numerators
    // and their cross products in 128 bits.
    Wide num = 0;
    I den = 0;
    int row = -1, pos = -1;
    I least = 1ULL << 42, greatest = 0;
    for (int j = 0; j < L; ++j) {
      for (int i = 0; i < A; ++i) {
        int q0 = 2 * i + scale;
        int q1 = 2 * i / 3 + int(inner && i % 3);
        assert(q1 == odd[i] && min(A, q0) == even[i]);
        I d = v[j * pitch + i];
        assert(d && d < (1ULL << 42));
        least = min(least, d);
        greatest = max(greatest, d);
        Wide t = Wide(w[L + j]) * v[((j + L) / 2) * pitch + q1];
        if (q0 < A)
          t += Wide(w[j]) * v[j / 2 * pitch + q0];
        assert(t && t < (Wide(1) << 73));
        if (!den || (inner ? t * den < num * d : t * den > num * d)) {
          row = j;
          pos = i;
          num = t;
          den = d;
        }
      }
    }
    cout << I(num >> 64) << ' ' << I(num) << ' ' << den << ' ' << row << ' '
         << pos << ' ' << least << ' ' << greatest << endl;
  }
}
