// Discard an excursion only if its signed counts are an integral combination
// of earlier ones. Check the coefficient sizes as we go.
#pragma once
#include "_signed538.hpp"

namespace st {
struct Lattice {
  using Row = array<long long, N + 1>;
  map<int, Row> pivots;
  bool insert(const vector<int> &w) {
    Row v{};
    for (int t : w)
      v[abs(t)] += t > 0 ? 1 : -1;
    bool keep = false;
    for (int i = 1; i <= N; i++) {
      while (v[i]) {
        auto it = pivots.find(i);
        if (it == pivots.end()) {
          pivots[i] = v;
          return true;
        }
        auto &b = it->second;
        auto q = v[i] / b[i];
        if (q)
          for (int j = i; j <= N; j++)
            if (b[j]) {
              auto y = v[j] - (__int128)q * b[j];
              assert(y >= -1000000000000LL && y <= 1000000000000LL);
              v[j] = (long long)y;
            }
        if (v[i]) {
          assert(abs(v[i]) < abs(b[i]));
          swap(b, v);
          keep = true;
        }
      }
    }
    return keep;
  }
};
} // namespace st
