// Two lengths, the last block truncated as necessary. Aligned descriptors,
// then random word reads of unaligned primary and escaped fields.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <deque>
#include <iostream>
#include <numeric>
#include <utility>
#include <vector>

using namespace std;
namespace {
constexpr int U = 144;
constexpr int inf = 1 << 28;
using Count = int64_t;
struct alignas(64) Row {
  int z[U]{};
};
struct Frontier {
  int i, z;
};
struct Option {
  int cost, h, u, v, k;
};

template <int price> struct Search {
  static_assert(price == 0 || price == 1);
  using Byte = conditional_t<price == 0, uint8_t, uint16_t>;
  static constexpr int unit = price ? 1 : 4;
  static constexpr int none = price ? 65535 : 255;
  static constexpr int margin = price ? 16 : 12;
  int n;
  vector<Row> P;
  Row width, cap, g;
  vector<int> tail, limit;
  vector<vector<Byte>> edges;
  vector<Frontier> left, right;
  int gap = 0, ba = 0, bb = 0;
  Count allocated = 0, visited = 0, trials = 0, reads = 0;

  explicit Search(vector<pair<int, int>> const &records)
      : n(int(records.size())), P(n + 1), tail(n + 1), limit(n), edges(n),
        left(n + 2), right(n + 2) {
    for (int j = 0; j < U; j++) {
      int u = j / 12 + 1, v = j % 12 + 1;
      width.z[j] = u + v;
      cap.z[j] = 1 << v;
      g.z[j] = gcd(width.z[j], 64);
      for (int i = 0; i < n; i++) {
        auto [a, b] = records[i];
        int x = 1 << (u - 1), y = 1 << (v - 1);
        P[i + 1].z[j] = P[i].z[j] + int(a <= -x || a >= x || b < -y || b >= y);
      }
    }
  }

  // One descriptor and one primary per entry. A word boundary in
  // the interior of a payload costs an extra read unless at a seam.
  inline int quote(int h, int k, int j) const {
    int z = width.z[j] * h;
    int words = (z + 22 * k + 63) >> 6;
    int val = 4 + 8 * words;
    if constexpr (price) {
      int primary = (h - 1) * g.z[j] >> 6;
      // z + 22 i == 0 (mod 64) iff z even and i == -3z/2 (mod 32).
      int first = (32 - ((3 * (z >> 1)) & 31)) & 31;
      int side = (z & 1) ? 0 : (k + 31 - first) >> 5;
      val += 2 * h + k + words - 1 - primary - side;
    }
    return k <= cap.z[j] ? val : inf;
  }
  inline int fee(int i, int h) const {
    auto &a = P[i], &b = P[i + h];
    int best = inf;
#pragma omp simd reduction(min : best)
    for (int j = 0; j < U; j++) {
      int k = b.z[j] - a.z[j];
      best = min(best, quote(h, k, j));
    }
    return best;
  }

  // Exact arbitrary-partition storage optimum. At positive word price
  // relax just the numbers of seams to give a consistent lower bound.
  void lower() {
    using Bin = deque<pair<int, int>>;
    vector<array<Bin, 64>> F(U);
    vector<int> D(n + 1);
    for (int i = n - 1; i >= 0; i--) {
      int best = inf;
      for (int u = 0; u < U; u++) {
        auto &G = F[u];
        auto pos = [&](int t) { return width.z[u] * t + 22 * P[t].z[u]; };
        auto value = [&](int t) {
          return (512 + price * 64) * (pos(t) >> 6) +
                 price * ((128 - g.z[u]) * t + 62 * P[t].z[u]);
        };
        int j = i + 1;
        int a = D[j] + value(j);
        Bin &h = G[pos(j) & 63];
        while (!h.empty() && h.back().first >= a)
          h.pop_back();
        h.push_back({a, j});
        int stop = P[i].z[u] + cap.z[u];
        int r = pos(i) & 63;
        int q = (4 - 2 * price) * 64 - value(i);
        for (int k = 0; k < 64; k++) {
          auto &z = G[k];
          while (!z.empty() && P[z.front().second].z[u] > stop)
            z.pop_front();
          if (!z.empty())
            best =
                min(best, z.front().first + q + (512 + price * 64) * (k > r));
        }
      }
      assert(best >= 0 && best < inf);
      D[i] = best;
      tail[i] = (best + 63) / 64;
    }
  }

  int excess(int i, int h) const {
    int x = fee(i, h) + tail[i + h] - tail[i];
    assert(x >= 0 && x % unit == 0);
    return x / unit;
  }
  inline int lookup(int i, int h) {
    if (h >= limit[i])
      return none - 1;
    auto &v = edges[i][h];
    if (v == none) {
      reads++;
      v = Byte(min(none - 1, excess(i, h)));
    }
    return v;
  }

  // At each depth endpoints are ordered by number of long blocks.
  // The short successor can meet only the preceding long successor.
  void solve(int a, int b) {
    trials++;
    Frontier *p = left.data(), *q = right.data();
    int m = 1;
    p[0] = {0, 0};
    while (m) {
      int y = 0;
      visited += m;
      for (int j = 0; j < m; j++) {
        auto [i, z] = p[j];
        int s = n - i;
        if (s <= b) {
          int u = z + lookup(i, s);
          if (u < gap) {
            gap = u;
            ba = a;
            bb = b;
          }
        }
        if (s > a) {
          int u = z + lookup(i, a);
          if (u < gap) {
            if (y && q[y - 1].i == i + a)
              q[y - 1].z = min(q[y - 1].z, u);
            else
              q[y++] = {i + a, u};
          }
        }
        if (s > b) {
          int u = z + lookup(i, b);
          if (u < gap)
            q[y++] = {i + b, u};
        }
      }
      swap(p, q);
      m = y;
    }
  }

  void allocate() {
    for (int i = 0; i < n; i++) {
      // Splitting on an even index costs at most margin. A
      // rejected prefix excludes every longer edge at this start.
      int x = 1, y = (n - i) / 2 + 1;
      while (x < y) {
        int h = (x + y) / 2;
        if (excess(i, 2 * h) * unit >= gap * unit + margin)
          y = h;
        else
          x = h + 1;
      }
      limit[i] = min(n - i + 1, 2 * x);
      edges[i].assign(limit[i], Byte(none));
      allocated += limit[i];
    }
  }

  void witness(int a, int b, int optimum) const {
    vector<int> cost(n + 1, inf), next(n);
    cost[n] = 0;
    for (int i = n - 1; i >= 0; i--) {
      for (int h : {min(a, n - i), min(b, n - i)}) {
        int c = fee(i, h) + cost[i + h];
        if (c < cost[i]) {
          cost[i] = c;
          next[i] = i + h;
        }
      }
    }
    assert(cost[0] == optimum);
    cout << a << " " << b << " " << optimum;
    for (int i = 0; i < n; i = next[i]) {
      int h = next[i] - i;
      Option o{inf, h, 0, 0, 0};
      for (int j = 0; j < U; j++) {
        int k = P[i + h].z[j] - P[i].z[j], val = quote(h, k, j);
        if (val < o.cost || (val == o.cost && k < o.k))
          o = {val, h, j / 12 + 1, j % 12 + 1, k};
      }
      assert(o.cost + cost[next[i]] == cost[i]);
      cout << " " << h << " " << o.u << " " << o.v << " " << o.k;
    }
    cout << "\n";
  }

  void run() {
    lower();
    int best = inf, L = 0;
    for (int j = 1; j <= n; j++) {
      int u = 0;
      for (int i = 0; i < n; i += j)
        u += fee(i, min(n - i, j));
      if (u < best) {
        best = u;
        L = j;
      }
    }
    gap = (best - tail[0]) / unit;
    assert(gap >= 0 && gap < none - 1);
    ba = bb = L;
    allocate();
    for (int a = 32; a < limit[0]; a += 32)
      for (int b = a + 32; b <= 2 * limit[0] && b < n - a; b += 32)
        solve(a, b);
    int start = gap;
    for (int a = 1; a < limit[0]; a++) {
      int z = 0, m = 0;
      for (int i = a; i < n; i += a) {
        z += lookup(i - a, a);
        if (z >= gap)
          break;
        int c = z + lookup(i, n - i);
        if (c < gap) {
          ba = min(a, n - i);
          bb = max(a, n - i);
          gap = c;
        }
        m = max(m, limit[i]);
      }
      // If b starts it must fit at 0. Otherwise it must fit
      // after some nonempty prefix of short blocks.
      int last = min(n - a + 1, max(limit[0], m));
      for (int b = a + 1; b < last; b++) {
        if (b >= m && lookup(0, b) >= gap)
          continue;
        solve(a, b);
      }
    }
    cout << tail[0] << " " << tail[0] + unit * start << " " << trials << " "
         << visited << " " << reads << " " << allocated << "\n";
    witness(L, L, best);
    witness(ba, bb, tail[0] + unit * gap);
    cout << flush;
  }
};
} // namespace
int main(int argc, char **argv) {
  assert(argc == 2);
  int h = atoi(argv[1]);
  int n;
  while (cin >> n) {
    assert(n > 0 && n < 65536);
    vector<pair<int, int>> X(n);
    for (auto &[a, b] : X) {
      int mark;
      cin >> a >> b >> mark;
    }
    if (!h)
      Search<0>(X).run();
    else
      Search<1>(X).run();
  }
}
