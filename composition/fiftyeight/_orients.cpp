// Screen balanced expansions by orientations of the cubic core.
// Reuse the LVII canonical tests and exact signed Walsh transform.
#define main archived_main
#include "../fiftyseven/_colours.cpp"
#undef main

using W = uint64_t;
struct Form {
  int x = 0, c = 0, a = 0;
  Form flip() const { return {x, c, a ^ 1}; }
  void add(Form f) {
    x ^= f.x;
    c ^= f.c;
    a ^= f.a;
  }
  int eval(int mask, int u) const {
    return __builtin_parity(c & mask) ^ __builtin_parity(x & u) ^ a;
  }
};
struct Cores : Solver {
  int low;
  int deg[N]{};
  vector<int> colors;
  Long passed = 0, checked = 0;
  Long counts[D + 1]{};
  Cores(int b, int low) : Solver(b), low(low) {
    for (int mask = 1; mask < (1 << n); mask += 2)
      if (__builtin_popcount(mask) == b - 1)
        colors.push_back(mask);
  }
  template <int parts> void screen() {
    // At each cubic vertex xor(outgoing) is the row bit.
    // Two incident forms determine the third.
    Form f[N][2];
    int k[N]{}, seen = 1, bit = 1, parent[N]{};
    for (int i = 0; i < int(E.size()); ++i) {
      auto [u, v] = E[i];
      assert(seen & (1 << u));
      chord[i] = 0;
      if (seen & (1 << v)) {
        chord[i] = bit;
        f[u][k[u]++] = {bit, 0, 0};
        f[v][k[v]++] = {bit, 0, 1};
        bit *= 2;
      } else {
        seen |= 1 << v;
        parent[v] = u;
      }
    }
    assert(bit == 64 * parts);
    int keys[N][2];
    alignas(64) W ok[N][4][parts]{};
    for (int i = n - 1; i >= 0; --i) {
      assert(k[i] == 2);
      Form a = f[i][0], d = f[i][1];
      if (i) {
        Form e = a.flip();
        e.add(d);
        e.c ^= 1 << i;
        int p = parent[i];
        if (p || k[p] < 2)
          f[p][k[p]++] = e;
      }
      a.c ^= 1 << i;
      d.c ^= 1 << i;
      keys[i][0] = a.c;
      keys[i][1] = d.c;
      for (int t = 0; t < bit; ++t) {
        int z = a.eval(0, t) + 2 * d.eval(0, t);
        ok[i][z][t / 64] |= W(1) << (t % 64);
      }
      for (auto &row : ok[i])
        for (auto &x : row)
          x = ~x;
    }
    ++total;
    for (int mask : colors) {
      W good[parts];
      fill(good, good + parts, ~W(0));
      for (int i = 0; i < n; ++i) {
        int z = __builtin_parity(keys[i][0] & mask) +
                2 * __builtin_parity(keys[i][1] & mask);
        for (int j = 0; j < parts; ++j)
          good[j] &= ok[i][z][j];
      }
      int m = 0;
      for (auto w : good)
        m += __builtin_popcountll(w);
      ++counts[m];
      if (m < low || (!(m & 1) && m < 2 * low))
        continue;
      ++passed;
      price(mask);
      assert(count == m);
    }
  }
  void visit(int i, int known, int j = 0) {
    if (i == n) {
      ++checked;
      if (!skip()) {
        if (b == 9)
          screen<8>();
        else if (b == 8)
          screen<4>();
        else
          screen<2>();
      }
      return;
    }
    if (i >= known)
      return;
    if (deg[i] == 3) {
      visit(i + 1, known);
      return;
    }
    for (int v = max(j, i + 1); v <= known && v < n; ++v) {
      if (deg[v] == 3)
        continue;
      ++deg[v];
      ++deg[i];
      E.emplace_back(i, v);
      visit(i, max(v + 1, known), v);
      E.pop_back();
      --deg[v];
      --deg[i];
    }
  }
};
int main(int argc, char **argv) {
  assert(argc == 3);
  Cores c(atoi(argv[1]), atoi(argv[2]));
  assert(c.b >= 7 && c.b <= 9);
  c.visit(0, 1);
  cout << "counts " << c.checked << " " << c.total << " " << c.passed << "\n";
  for (int m = 0; m <= 1 << c.b; ++m)
    if (c.counts[m])
      cout << "match " << m << " " << c.counts[m] << "\n";
  c.print();
}
