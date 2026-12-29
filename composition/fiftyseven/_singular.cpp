// Necessary sign and magnitude tests for two simultaneous Walsh pairings.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <vector>

using Word = std::array<int, 6>;
using Map = std::array<int, 16>;
using Bits = uint32_t;
using Cost = uint64_t;

inline int high(int edge) { return edge >> 4; }
inline int low(int edge) { return edge & 15; }
inline int slope(int e) { return high(e) ^ low(e); }
inline int bit(int x, int y) { return __builtin_parity(unsigned(x & y)); }
inline int join(int x, int y) { return x < y ? x * 16 + y : y * 16 + x; }
inline Bits unit(int i) { return 1u << i; }

struct Cell {
  int a, b;
  int chi, delta, invert;
  Cell() = default;
  Cell(int x, int y) {
    a = bit(slope(x), high(y));
    b = bit(high(x), slope(y));
    chi = bit(high(x), high(y));
    invert = bit(slope(x), slope(y));
    delta = a ^ b ^ invert;
  }
};

struct Reduce {
  Bits base[31]{};
  bool add(Bits v) {
    while (v >= 2) {
      int k = __builtin_ctz(v >> 1);
      if (!base[k]) {
        base[k] = v;
        return true;
      }
      v ^= base[k];
    }
    return !v;
  }
};

struct Join {
  int f[24];
  Join() {
    for (int i = 0; i < 24; i++)
      f[i] = i;
  }
  inline int get(int i) {
    while (f[i] != i)
      i = f[i];
    return i;
  }
  inline void bind(int i, int j) { f[get(i)] = get(j); }
};

template <class T>
void matching(Word &w, int min, int avail, int k, int n, T &&accept) {
  if (k == n) {
    accept(w);
    return;
  }
  assert(k >= 0 && k < 6);
  for (int i = min; i < 15; i++)
    if (avail & (1 << i)) {
      avail ^= 1 << i;
      if (__builtin_popcount(unsigned(avail)) < 2 * (n - k) - 1)
        break;
      for (int j = i + 1; j < 16; j++)
        if (avail & (1 << j)) {
          w[k] = join(i, j);
          matching(w, i + 1, avail ^ (1 << j), k + 1, n, accept);
        }
    }
  w[k] = 0;
}

std::array<std::vector<Map>, 16> changes;
void setup() {
  for (int a = 1; a < 16; a++)
    for (int b = 1; b < 16; b++)
      for (int c = 1; c < 16; c++)
        for (int d = 1; d < 16; d++) {
          int mask = 0;
          Map m{};
          for (int i = 0; i < 16; i++) {
            int t = (i & 1 ? a : 0) ^ (i & 2 ? b : 0) ^ (i & 4 ? c : 0) ^
                    (i & 8 ? d : 0);
            m[i] = t;
            mask |= 1 << t;
          }
          if (mask != 65535)
            continue;
          for (int i = 1; i < 16; i++)
            if (m[i] == 1)
              changes[i].push_back(m);
        }
  for (int i = 1; i < 16; i++)
    assert(changes[i].size() == 1344);
}

Cost pack(const Word &a, int n) {
  Cost v = 0;
  for (int i = 0; i < n; i++)
    v = (v << 8) | a[i];
  return v;
}

std::map<Word, Cost> orbits(int n) {
  std::set<Cost> visited;
  std::map<Word, Cost> result;
  Word g{};
  g[0] = 1;
  Cost n0 = 0;
  matching(g, 2, 65532, 1, n, [&](const Word &a) {
    n0++;
    if (visited.count(pack(a, n)))
      return;
    Cost before = visited.size();
    for (int k = 0; k < n; k++)
      for (int j : {high(a[k]), low(a[k])})
        for (const auto &m : changes[slope(a[k])]) {
          Word r{};
          for (int i = 0; i < n; i++)
            r[i] = join(m[j ^ high(a[i])], m[j ^ low(a[i])]);
          for (int i = 1; i < n; i++)
            for (int l = i; l > 0 && r[l] < r[l - 1]; l--)
              std::swap(r[l], r[l - 1]);
          assert(r[0] == 1);
          visited.insert(pack(r, n));
        }
    Cost v = (visited.size() - before) * 120;
    assert(v % n == 0);
    result.emplace(a, v / n);
  });
  assert(n0 == visited.size());
  return result;
}

struct Stats {
  Cost stage[4]{};
  Word A{}, B{};
};

struct Board {
  int n, m;
  Cell t[6][256];
  Word a{};
  std::map<int, Stats> counts;
  explicit Board(int n, int m) : n(n), m(m) { assert(n + m <= 10); }
  void visit(const Word &b, Cost mul) {
    int u = 0, v = 0, w = 0;
    for (int i = 0; i < n; i++)
      for (int j = 0; j < m; j++)
        if (t[i][b[j]].invert) {
          u |= 1 << i;
          v |= 1 << j;
          w++;
        }
    auto &R = counts[w];
    R.stage[0] += mul;
    Reduce signs;
    Join groups;
    int seen = 0, all_rows = 0, all_cols = 0;
    for (int i = 0; i < n; i++)
      for (int j = 0; j < m; j++) {
        const auto &c = t[i][b[j]];
        if (c.invert)
          continue;
        int k = i * 2 + c.a, l = (n + j) * 2 + c.b;
        seen |= (1 << k) | (1 << l);
        groups.bind(k, l);
        if (!signs.add(unit(1 + k) | unit(1 + l) | c.chi))
          return;
      }
    R.stage[1] += mul;
    for (int i = 0; i < n + m; i++) {
      int r = groups.get(2 * i), s = groups.get(2 * i + 1);
      if (r == s)
        return;
      if (((seen >> (2 * i)) & 3) == 3) {
        if (i < n)
          all_rows |= 1 << i;
        else
          all_cols |= 1 << (i - n);
      }
      for (int j = (i < n ? 0 : n); j < i; j++) {
        if (slope(i < n ? a[i] : b[i - n]) != slope(j < n ? a[j] : b[j - n]))
          continue;
        if (r == groups.get(2 * j) && s == groups.get(2 * j + 1))
          return;
      }
    }
    R.stage[2] += mul;
    if (all_rows && all_cols) {
      u |= all_rows;
      v |= all_cols;
    }
    for (int i = 0; i < n; i++)
      if (u & (1 << i))
        for (int j = 0; j < m; j++)
          if (v & (1 << j)) {
            const auto &c = t[i][b[j]];
            Bits z = unit(1 + 2 * (n + m) + i) | unit(1 + 2 * (n + m) + n + j) |
                     c.delta;
            if (!c.invert)
              z |= (3u << (1 + 2 * i)) | (3u << (1 + 2 * (n + j)));
            if (!signs.add(z))
              return;
          }
    R.stage[3] += mul;
    if (!R.A[0]) {
      R.A = a;
      R.B = b;
    }
    if (w <= 3 && n + m == 8) {
      for (int y = 1; y < 16; y++) {
        Word r{};
        for (int j = 0; j < m; j++)
          r[j] = join(high(b[j]) ^ y, low(b[j]) ^ y);
        for (int i = 1; i < m; i++)
          for (int l = i; l > 0 && r[l] < r[l - 1]; l--)
            std::swap(r[l], r[l - 1]);
        if (r < b)
          return;
      }
      std::cout << "trace " << w;
      for (int i = 0; i < n; i++)
        std::cout << ' ' << a[i];
      for (int j = 0; j < m; j++)
        std::cout << ' ' << b[j];
      std::cout << '\n';
    }
  }

  void run() {
    auto reps = orbits(n);
    Cost total = 0;
    Word w{};
    for (const auto &[g, f] : reps) {
      a = g;
      total += f;
      for (int i = 0; i < n; i++)
        for (int r = 0; r < 15; r++)
          for (int s = r + 1; s < 16; s++)
            t[i][join(r, s)] = Cell(a[i], join(r, s));
      matching(w, 0, 65535, 0, m, [&](const Word &b) { visit(b, f); });
    }
    std::cout << "profile " << n << ' ' << m << ' ' << reps.size() << ' '
              << total << '\n';
    for (const auto &[r, h] : counts) {
      std::cout << r;
      for (Cost x : h.stage)
        std::cout << ' ' << x;
      if (h.stage[3]) {
        for (int i = 0; i < n; i++)
          std::cout << ' ' << h.A[i];
        for (int i = 0; i < m; i++)
          std::cout << ' ' << h.B[i];
      }
      std::cout << '\n';
    }
    std::cout.flush();
  }
};

int main() {
  setup();
  int n, m;
  while (std::cin >> n >> m) {
    assert(2 <= n && n <= 6 && 2 <= m && m <= 6);
    Board(n, m).run();
  }
}
