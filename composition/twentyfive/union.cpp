// Deterministic congruences and certificates by incompatible continuations.
#include "charts.hpp"
#include <numeric>

using namespace digits;
namespace {
using U = unsigned long long;
struct Rule {
  int one = 0, two = 0;
  bool compatible(Rule v) const { return !(one & v.two || two & v.one); }
  void add(Rule v) {
    one |= v.one;
    two |= v.two;
    assert(!(one & two));
  }
};
using Rows = array<U, N / 64>;
using Rules = vector<Rule>;
int bitcount(int x) { return __builtin_popcount(x); }
using Graph = __uint128_t;
Graph pair_bit(int i, int j) {
  if (j > i)
    swap(i, j);
  assert(i != j);
  return Graph(1) << (i * (i - 1) / 2 + j);
}
Graph graph(Rule x) {
  Graph g = 0;
  for (int i = 0; i < P; i++)
    for (int j = 0; j < i; j++)
      if (((x.one >> (2 * i)) & (x.two >> (2 * j)) & 3) ||
          ((x.two >> (2 * i)) & (x.one >> (2 * j)) & 3))
        g |= pair_bit(i, j);
  return g;
}
Graph split(const vector<int> &groups) {
  Graph g = 0;
  int prev = 0;
  for (auto q : groups) {
    for (int i = 0; i < P; i++)
      if (q >> i & 1)
        for (int j = 0; j < P; j++)
          if (prev >> j & 1)
            g |= pair_bit(i, j);
    prev |= q;
  }
  return g;
}
map<Graph, vector<int>> cache_;
const vector<int> &color(Graph g) {
  auto [it, ok] = cache_.try_emplace(g);
  if (ok) {
    auto &opt = it->second;
    int adj[P] = {};
    for (int i = 0; i < P; i++) {
      opt.push_back(1 << i);
      for (int j = 0; j < i; j++)
        if (g & pair_bit(i, j))
          adj[i] |= 1 << j;
    }
    vector<int> selected;
    auto visit = [&](auto &visit, int i) -> void {
      if (selected.size() >= opt.size())
        return;
      if (i == P) {
        opt = selected;
        return;
      }
      for (int j = 0; j < (int)selected.size(); j++)
        if (!(adj[i] & selected[j])) {
          selected[j] |= 1 << i;
          visit(visit, i + 1);
          selected[j] ^= 1 << i;
        }
      selected.push_back(1 << i);
      visit(visit, i + 1);
      selected.pop_back();
    };
    visit(visit, 0);
    assert(!(g & ~split(opt)));
  }
  return it->second;
}
vector<Graph> lower_colors(const Rules &a) {
  vector<Graph> v(N);
  for (int m = N - 1; m >= 0; --m) {
    v[m] = graph(a[m]);
    for (int b = 1; b < N; b *= 2)
      if (!(m & b))
        v[m] |= v[m | b];
  }
  return v;
}
// Every witness is a common sequence of insertions followed by a source reset.
vector<Rows> incompatible(const Rules &a) {
  vector<Rows> h(N);
  for (int i = 0; i < N; i++)
    for (int j = 0; j < i; j++)
      if (!a[i].compatible(a[j])) {
        h[i][j / 64] |= 1ULL << (j % 64);
        h[j][i / 64] |= 1ULL << (i % 64);
      }
  for (int b = 1; b < N; b *= 2) {
    U mask = 0;
    for (int i = 0; i < 64; i++)
      if (i & b)
        mask |= 1ULL << i;
    for (int i = 0; i < N; i++) {
      auto &x = h[i];
      auto &y = h[i | b];
      if (b < 64) {
        for (int k = 0; k < N / 64; k++) {
          auto v = y[k] & mask;
          x[k] |= v | (v >> b);
        }
      } else
        for (int k = 0; k < N / 64; k++)
          x[k] |= y[k | (b / 64)];
    }
  }
  return h;
}
unsigned shuffled(unsigned x, unsigned seed) {
  x += 0x6a09e667u * seed;
  x = (x ^ (x >> 16)) * 0x7feb352du;
  x = (x ^ (x >> 15)) * 0x846ca68bu;
  return x ^ (x >> 16);
}
vector<int> lower(const Rules &a, const vector<Graph> &g) {
  auto h = incompatible(a);
  vector<int> ord(N), clique, chi(N), count(N);
  iota(ord.begin(), ord.end(), 0);
  for (int i = 0; i < N; i++) {
    chi[i] = color(g[i]).size();
    for (U v : h[i])
      count[i] += __builtin_popcountll(v);
  }
  int best = 0;
  for (int t = 0; t < 6; t++) {
    auto score = [&](int i) {
      int a = t & 1 ? chi[i] : 0;
      return make_pair(a, t / 2 == 0   ? count[i]
                          : t / 2 == 1 ? -bitcount(i)
                                       : bitcount(i));
    };
    sort(ord.begin(), ord.end(), [&](int i, int j) {
      return score(i) == score(j) ? i < j : score(i) > score(j);
    });
    Rows good;
    good.fill(~0ULL);
    vector<int> w;
    int s = 0;
    for (int i : ord)
      if (good[i / 64] >> (i % 64) & 1) {
        w.push_back(i);
        s += chi[i];
        for (int j = 0; j < N / 64; j++)
          good[j] &= h[i][j];
      }
    if (s > best) {
      best = s;
      clique = w;
    }
  }
  // Local improvements by replacing each clique member with
  // a compatible choice of *pairwise conflicting* outsiders.
  vector<int> current = clique;
  for (int round = 0; round < 16; round++) {
    Rows selected{};
    for (int i : current)
      selected[i / 64] |= 1ULL << (i % 64);
    vector<vector<int>> blockers(N);
    vector<int> free;
    for (int i = 0; i < N; i++) {
      int x = -1;
      for (int k = 0; k < N / 64; k++) {
        U u = selected[k] & ~h[i][k];
        if (u) {
          if (x != -1 || (u & (u - 1))) {
            x = -2;
            break;
          }
          x = 64 * k + __builtin_ctzll(u);
        }
      }
      if (x >= 0)
        blockers[x].push_back(i);
      else if (x == -1)
        free.push_back(i);
    }
    int s = 0;
    vector<int> w;
    Rows good;
    good.fill(~0ULL);
    auto append = [&](int i) {
      w.push_back(i);
      s += chi[i];
      for (int k = 0; k < N / 64; k++)
        good[k] &= h[i][k];
    };
    for (int i : free)
      if (good[i / 64] >> (i % 64) & 1)
        append(i);
    for (int i : current) {
      auto &v = blockers[i];
      sort(v.begin(), v.end(), [&](int a, int b) {
        return shuffled(a, round) < shuffled(b, round);
      });
      int gain = chi[i];
      vector<int> replace = {i};
      for (int x : v)
        if (good[x / 64] >> (x % 64) & 1) {
          int total = chi[x];
          vector<int> tmp = {x};
          for (int y : v)
            if (good[y / 64] >> (y % 64) & 1) {
              bool ok = true;
              for (int q : tmp)
                if (!(h[y][q / 64] >> (q % 64) & 1)) {
                  ok = false;
                  break;
                }
              if (ok) {
                tmp.push_back(y);
                total += chi[y];
              }
            }
          if (total >= gain) {
            gain = total;
            replace = tmp;
          }
        }
      for (int j : replace)
        append(j);
    }
    current = w;
    if (s > best) {
      best = s;
      clique = w;
    }
  }
  long long edges = accumulate(count.begin(), count.end(), 0LL) / 2;
  cout << "bound " << best << " " << edges << " " << clique.size();
  for (int x : clique) {
    for (int y : clique)
      if (x != y)
        assert(h[x][y / 64] >> (y % 64) & 1);
  }
  for (int x : clique)
    cout << " " << x << " " << chi[x];
  cout << "\n";
  // Optional refinement. Replace a clique mask by a two-mask block.
  // Across blocks require a conflict after a freely chosen source
  // reset. Within one block use the two sources already present.
  vector<array<int, 4>> fields(N);
  for (int m = 0; m < N; m++)
    for (int i = 0; i < 12; i++)
      for (int k = 0; k < 4; k++)
        if ((k & 1 ? a[m].two : a[m].one) >> (2 * i + k / 2) & 1)
          fields[m][k] |= 1 << i;
  Rows chosen{};
  for (int m : clique)
    chosen[m / 64] |= 1ULL << (m % 64);
  vector<int> assigned(N);
  cout << "extra";
  for (int m = 0; m < N; m++) {
    int p = -1;
    for (int i = 0; i < N / 64; i++) {
      U diff = chosen[i] & ~h[m][i];
      if (!diff)
        continue;
      if (p != -1 || diff & (diff - 1)) {
        p = -2;
        break;
      }
      p = 64 * i + __builtin_ctzll(diff);
    }
    if (p < 0 || p == m || assigned[p])
      continue;
    int adj[24] = {};
    for (int i = 0; i < P; i++)
      for (int j = 0; j < i; j++) {
        if (g[p] & pair_bit(i, j)) {
          adj[i] |= 1 << j;
          adj[j] |= 1 << i;
        }
        if (g[m] & pair_bit(i, j)) {
          adj[i + P] |= 1 << (j + P);
          adj[j + P] |= 1 << (i + P);
        }
      }
    int tmax = (N - 1) ^ (p & m);
    for (int t = tmax;; t = (t - 1) & tmax) {
      for (int k = 0; k < 4; k++) {
        int right = fields[m | t][k ^ 1] << P;
        if (!right)
          continue;
        for (int b = fields[p | t][k]; b; b &= b - 1)
          adj[__builtin_ctz(b)] |= right;
      }
      if (!t)
        break;
    }
    for (int i = 0; i < P; i++)
      for (int j = P; j < 2 * P; j++)
        if (adj[i] >> j & 1)
          adj[j] |= 1 << i;
    int bestset = 0, threshold = chi[p];
    auto search = [&](auto &search, int taken, int pool) -> void {
      if (bitcount(taken) > threshold) {
        threshold = bitcount(taken);
        bestset = taken;
      }
      while (bitcount(taken) + bitcount(pool) > threshold) {
        int i = __builtin_ctz(pool);
        pool &= pool - 1;
        search(search, taken | (1 << i), pool & adj[i]);
      }
    };
    search(search, 0, (1 << 24) - 1);
    if (bestset) {
      chosen[m / 64] |= 1ULL << (m % 64);
      assigned[p] = assigned[m] = 1;
      cout << " " << p << " " << m << " " << bestset;
    }
  }
  cout << "\n";
  return clique;
}
struct Quotient {
  Rules a;
  vector<int> top;
  vector<int> maxima;
  int find(int m) const {
    while (top[m] != m)
      m = top[m];
    return m;
  }
  struct Update {
    int x, y;
    Rule old;
  };
  vector<Update> trail;
  bool merge(int i, int j) {
    i = find(i);
    j = find(j);
    if (i == j)
      return true;
    if ((i | j) != j && (i | j) != i)
      return merge(i, i | j) && merge(j, i | j);
    if (i > j)
      swap(i, j);
    if (!a[i].compatible(a[j]))
      return false;
    trail.push_back({i, j, a[j]});
    a[j].add(a[i]);
    top[i] = j;
    for (int b = 1; b < N; b *= 2)
      if (!(i & b) && !merge(i | b, j | b))
        return false;
    return true;
  }
  void forward(int mode) {
    iota(top.begin(), top.end(), 0);
    auto step = [&](int i, int b) {
      if (i & b)
        return;
      if (!merge(i, i | b)) {
        while (!trail.empty()) {
          auto [x, y, t] = trail.back();
          trail.pop_back();
          top[x] = x;
          a[y] = t;
        }
      } else
        trail.clear();
    };
    if (mode >= 10) {
      vector<int> bit(14), ord(N);
      iota(bit.begin(), bit.end(), 0);
      iota(ord.begin(), ord.end(), 0);
      auto cmp = [&](int a, int b) {
        return shuffled(a, mode) < shuffled(b, mode);
      };
      sort(bit.begin(), bit.end(), cmp);
      sort(ord.begin(), ord.end(), [&](int a, int b) {
        return bitcount(a) == bitcount(b) ? cmp(a, b)
                                          : bitcount(a) < bitcount(b);
      });
      if (mode % 2) {
        for (int b : bit)
          for (int m : ord)
            step(m, 1 << b);
      } else {
        for (int m : ord)
          for (int b : bit)
            step(m, 1 << b);
      }
    } else if (mode < 8) {
      for (int i = 0; i < N; i++)
        for (int b = 1; b < N; b *= 2)
          step(i, mode == 6 ? b : N / 2 / b);
    } else {
      for (int b = 1; b < N; b *= 2)
        for (int i = 0; i < N; i++)
          step(i, mode == 8 ? b : N / 2 / b);
    }
    for (int i = 0; i < N; i++)
      if (i == (top[i] = find(i)))
        maxima.push_back(i);
  }
  Quotient(const Rules &raw, int mode) : a(raw), top(N) {
    if (mode >= 6)
      forward(mode);
    else {
      vector<int> ord(N);
      iota(ord.begin(), ord.end(), 0);
      auto key = [&](int i) {
        int tie = mode & 1 ? i : -i;
        int level = mode < 2 ? -i
                    : mode < 4
                        ? -bitcount(i)
                        : -bitcount(i) * 25 - bitcount(a[i].one | a[i].two);
        return make_pair(level, tie);
      };
      sort(ord.begin(), ord.end(),
           [&](int i, int j) { return key(i) < key(j); });
      for (int m : ord) {
        int r = m;
        for (int b = 1; b < N; b *= 2)
          if (!(m & b)) {
            int u = top[m | b];
            if (!a[u].compatible(a[m]))
              continue;
            bool safe = true;
            for (int c = 1; c < N; c *= 2)
              if (!(m & c) && top[m | c] != top[u | c]) {
                safe = false;
                break;
              }
            if (safe) {
              r = u;
              break;
            }
          }
        top[m] = r;
        if (r == m)
          maxima.push_back(m);
        else
          a[r].add(a[m]);
      }
    }
    for (int m = 0; m < N; m++) {
      assert((m | top[m]) == top[m]);
      for (int c = 1; c < N; c *= 2)
        assert(top[m | c] == top[top[m] | c]);
    }
    sort(maxima.rbegin(), maxima.rend());
  }
  vector<int> targets(int m) const {
    vector<int> z;
    for (int b = 1; b < N; b *= 2)
      if (!(m & b))
        z.push_back(top[m | b]);
    return z;
  }
};
struct Policy {
  int upper = P * N + 1, lower = -1, method = -1;
  vector<int> rep, choice;
  vector<vector<int>> colors;
  void try_order(const Rules &raw, int mode) {
    Quotient q(raw, mode);
    vector<Graph> demand(N);
    int lb = 0;
    for (int m : q.maxima) {
      Graph g = graph(q.a[m]);
      for (int v : q.targets(m))
        g |= demand[v];
      demand[m] = g;
      lb += color(g).size();
    }
    for (int route = 0; route < 2; route++) {
      vector<Graph> edges(N);
      vector<vector<int>> groups(N);
      int s = 0;
      for (int m : q.maxima) {
        Graph g = graph(q.a[m]);
        for (int v : q.targets(m))
          g |= edges[v];
        auto &p = groups[m];
        if (route == 0)
          p = color(g);
        else {
          // Allow confluent descendants by adhering to a root coloring.
          auto root = color(demand[q.top[0]]);
          for (auto c : root) {
            bool moved = false;
            for (int &old : p) {
              bool ok = true;
              for (int i = 0; i < P; i++)
                if (old >> i & 1)
                  for (int j = 0; j < P; j++)
                    if (c >> j & 1 && (g & pair_bit(i, j)))
                      ok = false;
              if (ok) {
                old |= c;
                moved = true;
                break;
              }
            }
            if (!moved)
              p.push_back(c);
          }
        }
        edges[m] = split(p);
        assert(!(g & ~edges[m]));
        s += p.size();
      }
      cout << " " << s;
      if (s < upper) {
        upper = s;
        lower = lb;
        method = 2 * mode + route;
        colors = groups;
        rep = q.top;
        choice.assign(N, 0);
        for (int m : q.maxima)
          for (int c : colors[m]) {
            int val = 0;
            for (int i = 0; i < P; i++)
              if (c >> i & 1)
                val |= (q.a[m].two >> (2 * i)) & 3;
            for (int i = 0; i < P; i++)
              if (c >> i & 1)
                choice[m] |= val << (2 * i);
          }
      }
    }
    cout << " " << q.maxima.size() << " " << lb;
  }
  int exact() {
    vector<int> live(N);
    vector<Graph> g(N);
    vector<int> seen(N, -1);
    int s = 0;
    for (int m = N - 1; m >= 0; --m) {
      int y = choice[rep[m]];
      Rule r{((1 << 24) - 1) ^ y, y};
      g[m] = graph(r);
      for (int b = 1; b < N; b *= 2)
        if (!(m & b)) {
          int v = m | b;
          live[m] |= live[v];
          g[m] |= g[v];
          if (choice[rep[v]] != y)
            live[m] |= b;
        }
      int &p = seen[live[m]];
      if (p < 0) {
        p = m;
        s += color(g[m]).size();
      } else
        assert(g[p] == g[m] && choice[rep[p]] == y);
    }
    return s;
  }
  void validate(const Rules &a) {
    int states = 0;
    vector<array<int, P>> id(N);
    for (int m = 0; m < N; m++)
      if (m == rep[m])
        for (int c : colors[m]) {
          for (int i = 0; i < P; i++)
            if (c >> i & 1)
              id[m][i] = states;
          ++states;
        }
    assert(states == upper && exact() == upper);
    for (int m = 0; m < N; m++) {
      int r = rep[m], y = choice[r];
      assert(!(a[m].one & y) && !(a[m].two & ~y));
      for (int b = 1; b < N; b *= 2)
        assert(rep[m | b] == rep[r | b]);
      for (int c : colors[r]) {
        int j = __builtin_ctz(c);
        for (int i = 0; i < P; i++)
          if (c >> i & 1) {
            assert(!(((y >> (2 * i)) ^ (y >> (2 * j))) & 3));
            for (int b = 1; b < N; b *= 2)
              assert(id[rep[m | b]][i] == id[rep[m | b]][j]);
          }
      }
    }
    cout << "\npolicy " << upper << " " << lower << " " << method;
    for (int m = 0; m < N; m++)
      cout << " " << rep[m];
    cout << "\nchoices";
    for (int m = 0; m < N; m++)
      if (m == rep[m]) {
        cout << " " << choice[m] << " " << colors[m].size();
        for (int c : colors[m])
          cout << " " << c;
      }
    cout << "\n";
  }
};
} // namespace
int main() {
  Charts c;
  for (int j = 0; j < (int)c.menus.size(); j++) {
    auto g = c.read(j);
    Rules a(N);
    for (int m = 0; m < N; m++)
      for (int i = 0; i < P; i++)
        for (int d = 0; d < 2; d++) {
          auto x = abs(g[m | A][2 * i][d]), y = abs(g[m | B][2 * i][d]);
          assert(abs(g[m | A][2 * i + 1][d]) == abs(g[m | B][2 * i + 1][d]));
          int bit = 1 << (2 * i + d);
          if (x < y)
            a[m].one |= bit;
          if (y < x)
            a[m].two |= bit;
        }
    auto l = lower_colors(a);
    lower(a, l);

    Policy p;
    cout << "trial";
    for (int mode = 0; mode < 24; mode++)
      p.try_order(a, mode);
    p.validate(a);
  }
}
