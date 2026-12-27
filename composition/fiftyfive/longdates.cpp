// Lift a necessary deletion graph back to the full 83-date calendar.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <unordered_map>
#include <vector>

using namespace std;
using State = array<unsigned char, 8>;
constexpr int M = 512, K = 26;
using Step = pair<int, int>;
struct Original {
  int count, n, w[3];
};
struct Hash {
  template <class T> size_t operator()(T const &x) const {
    uint64_t t = 47;
    for (auto u : x)
      t = (t ^ u) * 0x9E3779B185EBCA87ull;
    return t ^ (t >> 31);
  }
};
// Keep the two dates. Forget all other dates but remember the multiset
// of their nonzero entries. Every temporary name can be reused freely,
// except the distinct originals and final names at the two main dates.
struct Graph {
  struct Move {
    int source, token;
    State target;
  };
  struct Entry {
    int result = 0;
    bool complete = false;
    vector<Move> moves;
  };
  int x, y, unique, all, cut;
  vector<int> cover, labels;
  unordered_map<uint64_t, Entry> costs;
  uint64_t key(State s, int d) {
    uint64_t z = d;
    for (int u : s)
      z = z * 32 + u;
    return z;
  }
  bool solve(State s, int d, bool record = false) {
    int last = 2;
    while (last < 8 && s[last])
      ++last;
    int need = (s[0] != x) + (s[1] != y) + last - 2;
    if (need > d)
      return false;
    auto &e = costs[key(s, d)];
    if (e.result < 0 || (!record && e.result) || e.complete)
      return e.result > 0;
    if (!need && (!record || !d)) {
      e.result = 1;
      return true;
    }
    int held = 0;
    for (int t : s)
      if (t && t <= unique)
        held |= 1 << t;
    // At an empty helper a zero-to-zero replacement is also possible
    // if the budget has slack, irrespective of how many helpers are used.
    for (int j = 0; j <= last; ++j) {
      int old = j == last ? 0 : s[j];
      if (j > 2 && s[j - 1] == old)
        continue;
      int slot = j < 2 ? j : old + 2;
      int others = 0;
      for (int a = 0; a < last; ++a)
        if (a != j)
          others |= cover[s[a]];
      for (int t : labels) {
        if (j == 8 && t)
          continue;
        if (t && t <= unique && (held >> t & 1))
          continue;
        if ((others | cover[t]) != all)
          continue;
        State next = s;
        if (j < 8) {
          next[j] = t;
          sort(next.begin() + 2, next.end(), greater<>());
        }
        // On the main swap branch enforce both prices at every crossing.
        // A separate physical search handles the listed cheaper crossings.
        if (cut) {
          int fresh = 0, live = 0;
          for (int k : next) {
            live += k == 1 || k == 2;
            fresh += k > 2;
          }
          if (!live && 2 * fresh < cut)
            continue;
          if (((old == 1 && t == 2) || (old == 2 && t == 1)) &&
              2 * fresh + 1 < cut)
            continue;
        }
        if (solve(next, d - 1)) {
          e.result = 1;
          if (!record)
            return true;
          e.moves.push_back({slot, t, next});
        }
      }
    }
    e.complete = true;
    if (!e.result)
      e.result = -1;
    return e.result > 0;
  }
  auto const &steps(State s, int d) {
    bool ok = solve(s, d, true);
    assert(ok);
    return costs.at(key(s, d)).moves;
  }
};
using Key = array<int, 10>;
using U = __uint128_t;
struct Calendar {
  int n;
  Original data[M];
  int i, j, a, b, D, lo, hi;
  int used[83], goal[83], available[M], code[M];
  bool required[224];
  U positions[224];
  int first[129], bill;
  int cut = 0, slack = -1, forced[83]{}, mask = 0;
  vector<int> choices[K], support[224];
  Graph *chart;
  vector<Step> path, solution;
  unordered_map<Key, int, Hash> seen;
  long long visits = 0;
  int finalname(int t) {
    if (t < 83)
      return t;
    assert(available[t]);
    --available[t];
    data[n] = data[t];
    available[n] = 1;
    return n++;
  }
  void bit(int w, U v) {
    int x = 128;
    if (positions[w])
      x = (uint64_t)positions[w] ? __builtin_ctzll(positions[w])
                                 : 64 + __builtin_ctzll(positions[w] >> 64);
    if (x != 128) {
      if (!--first[x])
        ++bill;
    } else
      ++bill;
    positions[w] ^= v;
    if (positions[w]) {
      int y = (uint64_t)positions[w] ? __builtin_ctzll(positions[w])
                                     : 64 + __builtin_ctzll(positions[w] >> 64);
      if (!first[y]++)
        --bill;
    } else
      --bill;
  }
  void install(int h, int to) {
    U here = U(1) << h;
    int old = used[h];
    auto &r = data[old], &s = data[to];
    for (int z = 0; z < r.n; ++z)
      bit(r.w[z], here);
    for (int z = 0; z < s.n; ++z)
      bit(s.w[z], here);
    ++available[old];
    --available[to];
    used[h] = to;
  }
  void traverse(State state, int d, int cost) {
    if (cost >= hi)
      return;
    // Every unseen mandatory outside date needs an edit and a return.
    int diff = 0, k = 0, other = 0;
    Key touched{};
    for (int h = 0; h < 83; ++h) {
      diff += used[h] != goal[h];
      if (used[h] != h) {
        if (h != i && h != j && !forced[h])
          ++other;
        if (k == 8)
          return;
        touched[k++] = 1 + h * M + used[h];
      }
    }
    if (diff + 2 * popcount(unsigned(mask)) > d ||
        (slack >= 0 && other > slack))
      return;
    if (!diff) {
      assert(d == 0);
      hi = cost;
      solution = path;
      return;
    }
    touched[9] = mask;
    touched[8] = d;
    auto [it, ok] = seen.emplace(touched, cost);
    if (!ok) {
      if (it->second <= cost)
        return;
      it->second = cost;
    }
    ++visits;
    auto const &moves = chart->steps(state, d);
    for (auto const &m : moves) {
      int g = m.source;
      for (int z = -2; z < (g < 2 ? -1 : 83); ++z) {
        int h = g < 2 ? (g ? j : i) : (z == -2 ? 60 : z == -1 ? 65 : z);
        int prev = used[h];
        if (g >= 2 && ((z >= 0 && (h == 60 || h == 65)) || h == i || h == j ||
                       code[prev] != g - 2))
          continue;
        if (diff == d && goal[h] == prev)
          continue;
        if (diff + 1 == d && goal[h] == prev)
          continue;
        int mandatory[3], must = 0;
        for (int q = 0; q < data[prev].n; ++q) {
          int w = data[prev].w[q];
          if (required[w] && positions[w] == (U(1) << h))
            mandatory[must++] = w;
        }
        // Short lists by required owner have the same ordering as the
        // full token catalogue. Test the other required owners below.
        auto *options = &choices[m.token];
        for (int w = 0; w < must; ++w)
          if (support[mandatory[w]].size() < options->size())
            options = &support[mandatory[w]];
        for (int next : *options) {
          if (code[next] != m.token)
            continue;
          if (!available[next] || prev == next ||
              (diff == d && next != goal[h]))
            continue;
          int u = 0;
          for (int q = 0; q < data[next].n; ++q)
            for (int w = 0; w < must; ++w)
              u += data[next].w[q] == mandatory[w];
          if (u != must)
            continue;
          install(h, next);
          if (first[81] <= 2 && first[82] <= 1 && bill < hi) {
            path.emplace_back(h, next);
            int before = mask;
            mask &= ~forced[h];
            traverse(m.target, d - 1, max(cost, bill));
            mask = before;
            path.pop_back();
          }
          install(h, prev);
          if (hi == lo)
            return;
        }
      }
    }
  }
  void solve(map<vector<int>, Graph> &bank) {
    int was = n;
    for (int t = 0; t < n; ++t)
      available[t] = data[t].count - (t < 83);
    a = finalname(a);
    b = finalname(b);
    for (int h = 0; h < 83; ++h)
      goal[h] = used[h] = h;
    goal[i] = a;
    goal[j] = b;
    vector<int> keep;
    for (int h : {i, j})
      for (int z = 0; z < data[h].n; ++z) {
        int w = data[h].w[z];
        if (!(positions[w] & ~((U(1) << i) | (U(1) << j))))
          keep.push_back(w);
      }
    sort(keep.begin(), keep.end());
    keep.erase(unique(keep.begin(), keep.end()), keep.end());
    int u = 2;
    code[i] = 1;
    code[j] = 2;
    vector<int> cover{0};
    auto proj = [&](int h) {
      int x = 0;
      for (int z = 0; z < data[h].n; ++z)
        for (int t = 0; t < (int)keep.size(); ++t)
          if (keep[t] == data[h].w[z])
            x |= 1 << t;
      return x;
    };
    cover.push_back(proj(i));
    cover.push_back(proj(j));
    for (int t : {a, b})
      if (t >= 83) {
        code[t] = ++u;
        cover.push_back(proj(t));
      }
    set<int> other;
    for (int h = 0; h < was; ++h)
      if (h != i && h != j)
        other.insert(proj(h));
    for (int q : other)
      if (q || cut)
        cover.push_back(q);
    assert(cover.size() < K);
    for (int h = 0; h < was; ++h)
      if (h != i && h != j) {
        int x = proj(h);
        code[h] =
            (x || (cut && h >= 83))
                ? find(cover.begin() + u + 1, cover.end(), x) - cover.begin()
                : 0;
      }
    for (auto &r : choices)
      r.clear();
    for (int h = 0; h < n; ++h)
      choices[code[h]].push_back(h);
    for (int h = 0; h < n; ++h)
      for (int w = 0; w < data[h].n; ++w)
        support[data[h].w[w]].push_back(h);
    vector<int> record = {code[a], code[b], u, cut};
    record.insert(record.end(), cover.begin(), cover.end());
    chart = &bank[record];
    if (chart->cover.empty()) {
      chart->cut = cut;
      chart->x = code[a];
      chart->y = code[b];
      chart->unique = u;
      chart->cover = cover;
      chart->all = (1 << keep.size()) - 1;
      for (int h = 0; h < (int)cover.size(); ++h)
        chart->labels.push_back(h);
    }
    State start{1, 2};
    solution.clear();
    seen.clear();
    visits = 0;
    if (lo < hi && chart->solve(start, D)) {
      traverse(start, D, bill);
    }
    n = was;
  }
};
int main() {
  int groups;
  cin >> groups;
  for (int g = 0; g < groups; ++g) {
    Calendar base{};
    cin >> base.n;
    for (int t = 0; t < base.n; ++t) {
      auto &r = base.data[t];
      cin >> r.count >> r.n;
      for (int z = 0; z < r.n; ++z) {
        int &v = r.w[z];
        cin >> v;
        if (t < 83) {
          base.required[v] = 1;
          base.bit(v, U(1) << t);
        }
      }
    }
    assert(base.bill == 95);
    map<vector<int>, Graph> bank;
    int tests;
    cin >> tests;
    for (int k = 0; k < tests; ++k) {
      int t;
      Calendar c = base;
      cin >> t >> c.i >> c.j >> c.a >> c.b >> c.D >> c.lo >> c.hi;
      int helpers;
      cin >> c.cut >> c.slack >> helpers;
      for (int l = 0; l < helpers; ++l) {
        int h;
        cin >> h;
        c.forced[h] = 1 << l;
        c.mask |= 1 << l;
      }
      int old = c.hi;
      c.solve(bank);
      cout << g << " " << t << " " << c.hi << " " << c.visits;
      if (c.hi >= 0 && c.hi < old) {
        assert((int)c.solution.size() == c.D);
        for (auto [h, v] : c.solution)
          cout << " " << h << " " << v;
      }
      cout << "\n";
      if (k % 100 == 0)
        cout.flush();
    }
  }
}
