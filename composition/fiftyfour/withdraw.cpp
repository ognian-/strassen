// One named withdrawal, with arbitrary later additions and with a one-event
// horizon.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <omp.h>
#include <unordered_set>
#include <vector>
using namespace std;
using id = uint16_t;
using wide = unsigned long long;
constexpr int K = 9;
struct Entry {
  array<id, K> row{}; // positive means state index plus one
  int depth() const {
    int d = 0;
    while (d < K && row[d])
      ++d;
    return d;
  }
  auto operator<=>(const Entry &) const = default;
};
struct Hash {
  size_t operator()(const Entry &v) const {
    wide x, y;
    memcpy(&x, &v.row[0], 8);
    memcpy(&y, &v.row[4], 8);
    x = (x * 0xbf58476d1ce4e5b9ull) ^ y ^ v.row[8];
    x ^= x >> 30;
    x *= 0x94d049bb133111ebull;
    return x ^ (x >> 31);
  }
};
using Groups = vector<vector<Entry>>;

// Project the full answer to f and each deletion answer to g. f refines g.
// Equal projected residuals can now coincide even if both are proper.
void project(const Groups &real, const vector<id> &f, const vector<id> &g) {
  vector<vector<int>> parent(f.size());
  for (int u = 0; u < int(f.size()); u++) {
    auto &row = parent[f[u]];
    if (!row.empty())
      assert(g[row.front()] == g[u]);
    row.push_back(u);
  }
  wide counts[K + 1]{}, names[K + 1]{};
#pragma omp parallel for schedule(dynamic, 32)                                 \
    reduction(+ : counts[ : K + 1], names[ : K + 1])
  for (int j = 0; j < int(parent.size()); j++) {
    vector<Entry> out;
    for (int u : parent[j]) {
      for (auto &e : real[u]) {
        Entry key;
        int n = 0;
        for (int i = 0; i < K && e.row[i]; i++) {
          id a = g[e.row[i] - 1];
          if (a == g[u])
            continue;
          int p = n++;
          while (p && key.row[p - 1] > a + 1) {
            key.row[p] = key.row[p - 1];
            --p;
          }
          key.row[p] = a + 1;
        }
        out.push_back(key);
      }
    }
    sort(out.begin(), out.end());
    auto end = unique(out.begin(), out.end());
    for (auto it = out.begin(); it != end; it++) {
      int d = it->depth();
      counts[d]++;
      int ways = 1, run = 0;
      for (int r = 0; r < d; r++) {
        run = (r && it->row[r] == it->row[r - 1]) ? run + 1 : 1;
        ways *= K - r;
        assert(ways % run == 0);
        ways /= run;
      }
      names[d] += ways;
    }
  }
  printf("-1");
  for (int i = 0; i <= K; i++)
    printf(" %llu %llu", counts[i], names[i]);
  puts("");
}

int main() {
  id n, m;
  assert(fread(&n, 2, 1, stdin) == 1 && fread(&m, 2, 1, stdin) == 1);
  vector<id> T(size_t(n) * m);
  assert(fread(T.data(), 2, T.size(), stdin) == T.size());
  vector<vector<wide>> admitted(n, vector<wide>((m + 63) / 64));
  for (int i = 0; i < n; i++)
    for (int x = 0; x < m; x++)
      if (T[i * m + x] == i)
        admitted[i][x / 64] |= 1ull << (x % 64);
  Groups level(n), next(n), real(n);
  level[0].push_back({});
  vector<unordered_set<Entry, Hash>> seen(n);
  vector<int> robust(n, -1);
  robust[0] = 0;
  bool exhausted = false;
  for (int d = 1; d <= K; d++) {
    vector<int> order;
    for (int i = 0; i < n; i++)
      if (!level[i].empty())
        order.push_back(i);
    sort(order.begin(), order.end(),
         [&](int a, int b) { return level[a].size() > level[b].size(); });
    wide fresh = 0, expanded = 0, valid = 0;
#pragma omp parallel for schedule(dynamic, 1)                                  \
    reduction(+ : fresh, expanded, valid)
    for (int k = 0; k < int(order.size()); k++) {
      const int u = order[k];
      auto &past = seen[u];
      vector<pair<id, Entry>> result;
      const id *full = &T[u * m];
      for (const auto &prev : level[u]) {
        int s = prev.depth();
        const id *residual[K];
        for (int j = 0; j < s; j++)
          residual[j] = &T[(prev.row[j] - 1) * m];
        for (int x = 0; x < m; x++) {
          int w = full[x];
          if (u == w) {
            // A profile with no essential copy has one owner, its full state.
            if (robust[u] >= 0)
              continue;
            bool good = true;
            for (int j = 0; j < s; j++)
              if (residual[j][x] != u) {
                good = false;
                break;
              }
            if (good) {
              robust[u] = d;
              result.push_back({id(u), {}});
              ++fresh;
            }
            continue;
          }
          ++expanded;
          // Reorder any shortest input so the copy with largest proper
          // deletion state u arrives last. Its prefix must be shortest too.
          Entry key;
          key.row[0] = w;
          int q = 1;
          bool ok = true;
          for (int j = 0; j < s; j++) {
            id v = residual[j][x];
            if (v == w)
              continue;
            if (v >= u) {
              ok = false;
              break;
            }
            int h = q++;
            while (h > 1 && key.row[h - 1] > v + 1) {
              key.row[h] = key.row[h - 1];
              --h;
            }
            assert(h == 1 || key.row[h - 1] < v + 1);
            key.row[h] = v + 1;
          }
          if (!ok)
            continue;
          ++valid;
          if (past.insert(key).second) {
            ++fresh;
            Entry e;
            for (int j = 1; j < q; j++)
              e.row[j - 1] = key.row[j];
            e.row[q - 1] = u + 1;
            result.push_back({id(w), e});
          }
        }
      }
      vector<Entry>().swap(level[u]);
#pragma omp critical
      for (auto [j, p] : result)
        next[j].push_back(p);
    }
    swap(level, next);
    wide counts[2 * (K + 1)]{};
    for (int u = 0; u < n; u++)
      for (const auto &e : level[u]) {
        int s = e.depth();
        bool extra = s < d;
        if (!extra) {
          // A hidden new copy may be added precisely when a letter is
          // admitted by all proper deletion states.
          for (int k = 0; k < int(admitted[u].size()); k++) {
            wide mask = admitted[u][k];
            for (int j = 0; mask && j < s; j++)
              mask &= admitted[e.row[j] - 1][k];
            if (mask) {
              extra = true;
              break;
            }
          }
        }
        counts[2 * s + extra]++;
        if (extra || d == K)
          real[u].push_back(e);
      }
    printf("%d %llu %llu %llu", d, fresh, expanded, valid);
    for (wide a : counts)
      printf(" %llu", a);
    puts("");
    if (!fresh) {
      exhausted = true;
      break;
    }
  }
  assert(exhausted);
  seen.clear();
  for (int k = 0; k < 2; k++) {
    vector<id> g(n), f(n);
    assert(fread(g.data(), 2, n, stdin) == n &&
           fread(f.data(), 2, n, stdin) == n);
    project(real, g, g);
    project(real, f, g);
  }
}
