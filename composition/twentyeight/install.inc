// At most three moves can improve the incumbent. Enumerate their actual
// masks first. Only a shared frame couples the choices of signed writes.
void enumerate_masks(const Frame &f, array<int, 8> r, int bill, int D) {
  assert(bill - D <= 3 && *max_element(r.begin(), r.end()) <= 2);
  int need = 0, twice = 0;
  for (int h = 0; h < 8; h++) {
    if (r[h])
      need |= 1 << h;
    if (r[h] == 2)
      twice |= 1 << h;
  }
  assert(wt(twice) <= 1);
  vector<int> good;
  for (auto t : moves) {
    int ok = 0;
    for (int h = 0; h < 8; h++)
      if (t.m >> h & 1) {
        Mat a = f[h];
        a[t.j].plus(t.v);
        if (rank3(a) == 17)
          ok |= 1 << h;
      }
    good.push_back(ok);
  }
  // 0 for an eligible full write, 1 for a selected subset.
  using Options = array<vector<Move>, 2>;
  map<pair<int, int>, Options> cache;
  auto list = [&](int mask, int shared) -> const Options & {
    auto [it, created] = cache.try_emplace({mask, shared});
    if (created)
      for (size_t n = 0; n < moves.size(); ++n) {
        auto t = moves[n];
        if ((mask & t.m) != mask || ((good[n] | shared) & mask) != mask)
          continue;
        auto &opt = it->second[mask != t.m];
        if (!shared && !opt.empty())
          continue;
        t.c = t.m;
        t.m = mask;
        opt.push_back(t);
      }
    return it->second;
  };
  auto test_masks = [&](int a, int b = 0, int c = 0) {
    if (b && a > b)
      return;
    if (c && b > c)
      return;
    int joins = (a & b) | (b & c) | (c & a);
    if ((need & (a | b | c)) != need || (twice & joins) != twice)
      return;
    int n = 1 + bool(b) + bool(c);
    if (n + wt(a) + wt(b) + wt(c) != bill)
      return;
    // For n=3 exactly D writes are left. No frame appears three times.
    assert(!(a & b & c));
    array<int, 3> masks{a, b, c};
    const Options *sets[3];
    for (int i = 0; i < n; ++i)
      sets[i] = &list(masks[i], masks[i] & joins);
    witness.resize(n);
    for (int sel = 0; sel < (1 << n); ++sel) {
      bool live = true;
      for (int i = 0; i < n; i++)
        live &= !(*sets[i])[sel >> i & 1].empty();
      if (!live)
        continue;
      auto choose = [&](auto &self, int i) -> bool {
        if (i < n) {
          for (auto t : (*sets[i])[sel >> i & 1]) {
            witness[i] = t;
            if (self(self, i + 1))
              return true;
          }
          return false;
        }
        ++trials;
        for (int bits = joins; bits; bits &= bits - 1) {
          int h = __builtin_ctz(bits);
          Mat q = f[h];
          for (auto t : witness)
            if (t.m >> h & 1)
              q[t.j].plus(t.v);
          if (rank3(q) != 17)
            return false;
        }
        saveplan();
        return true;
      };
      choose(choose, 0);
    }
    witness.clear();
  };
  for (int a = 1; a < 256; a++) {
    test_masks(a);
    if (bill < D + 2)
      continue;
    for (int b = a; b < 256; b++) {
      test_masks(a, b);
      if (bill != D + 3 || ((a | b) & ~need) || ((a & b) & ~twice))
        continue;
      int c = (need & ~(a | b)) | (twice & ~(a & b));
      if (c)
        test_masks(a, b, c);
    }
  }
}
