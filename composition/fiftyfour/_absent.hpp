// Real, nested absent sets. Keep survivors first then furthest next
// compulsory use, breaking ties by the physical name.
#pragma once
#include "_shift.hpp"
using Bill = array<int, 4>;
Bill materialize(Program &g, const Order &o, const Schedule &path,
                 ostream *witness = nullptr) {
  int future[49][67]{};
  for (int j = 1; j <= 66; j++)
    if (g.uses[j] & endbit)
      future[48][j] = 49;
  for (int r = 47; r >= 0; --r) {
    int i = path[r];
    copy_n(future[r + 1], 67, future[r]);
    future[r][g.a[i]] = future[r][g.b[i]] = r + 1;
    // 0 means no later use. Other integers are one-based times, with
    // 49 for an output read beyond the 48 gates.
  }
  bool made[67]{};
  bool absent[2][67]{};
  fill_n(made + 1, 18, true);
  Bill b{};
  for (int r = 0; r <= 48; r++) {
    int i = r < 48 ? path[r] : 0;
    int live = 0;
    int key[18], n = 0;
    for (int j = 1; j <= 66; j++)
      if (made[j] && future[r][j]) {
        live++;
        if (j != g.a[i] && j != g.b[i])
          key[n++] = (50 - future[r][j]) * 128 + o.name[j];
      }
    assert(live <= 17 && (i || live == 6));
    for (int k = 0; k < 2; k++) {
      int demand = max(live - 14 - k, 0);
      b[k] += demand;
      bool pick[67]{};
      assert(n >= demand);
      for (int s = 0; s < demand; s++) {
        int id = 0, score = 100000;
        for (int p = 0; p < n; p++) {
          int j = o.orig[key[p] % 128];
          int v = key[p] + (absent[k][j] ? 0 : 8192);
          if (!pick[j] && v < score) {
            score = v;
            id = j;
          }
        }
        assert(id && made[id] && future[r][id] && id != g.a[i] && id != g.b[i]);
        assert(!k || absent[0][id]);
        pick[id] = true;
        b[2 + k] += !absent[k][id];
      }
      copy_n(pick, 67, absent[k]);
      if (witness)
        for (int j = 1; j <= 66; j++)
          if (pick[o.orig[j]])
            *witness << ' ' << j;
      if (witness)
        *witness << ' ' << 0;
    }
    if (i) {
      assert(!made[i] && made[g.a[i]] && made[g.b[i]]);
      made[i] = true;
    }
  }
  assert(b[0] + b[1] == g.check(path));
  return b;
}
