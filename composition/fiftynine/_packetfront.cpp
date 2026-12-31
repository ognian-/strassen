// Exact early menus and disjoint prescription certificates, in packet labels.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <vector>
using namespace std;
using K = uint64_t;
using Edge = vector<K>;
using Family = vector<Edge>;
static bool shorter(const Edge &v, const Edge &w) {
  return v.size() != w.size() ? v.size() < w.size() : v < w;
}
static void reduce(Family &H) {
  sort(H.begin(), H.end(), shorter);
  H.erase(unique(H.begin(), H.end()), H.end());
  int d = 0;
  for (auto &v : H) {
    bool keep = true;
    for (int i = 0; i < d; i++)
      if (includes(v.begin(), v.end(), H[i].begin(), H[i].end())) {
        keep = false;
        break;
      }
    if (keep) {
      if (&H[d] != &v)
        H[d].swap(v);
      d++;
    }
  }
  H.resize(d);
}
static bool hit(const Edge &a, const Edge &b) {
  auto i = a.begin(), j = b.begin();
  while (i != a.end() && j != b.end()) {
    if (*i == *j)
      return true;
    if (*i < *j)
      i++;
    else
      j++;
  }
  return false;
}
static int pack(const Family &H, int i, int need) {
  if (i == int(H.size()))
    return 0;
  Family G;
  for (int j = i + 1; j < int(H.size()); j++)
    if (!hit(H[i], H[j]))
      G.push_back(H[j]);
  int r = 1 + pack(G, 0, need - 1);
  if (r >= need || G.size() + i + 1 == H.size())
    return r;
  return max(r, pack(H, i + 1, need));
}
static int cover(const Family &H) {
  if (H.empty())
    return 0;
  int r = H.size();
  for (K x : H.front()) {
    Family G;
    for (auto &v : H)
      if (!binary_search(v.begin(), v.end(), x))
        G.push_back(v);
    r = min(r, 1 + cover(G));
    if (r == 1)
      break;
  }
  return r;
}
int bits(int m) { return __builtin_popcount(m); }
int spread(int c, int m) {
  int z = 0;
  for (; m; m &= m - 1, c >>= 1)
    if (c & 1)
      z |= m & -m;
  return z;
}
struct Info {
  Family reduced;
  set<K> options;
};
struct Row {
  K word;
  array<int, 3> bill;
};
using Index = array<int, 6>;
map<Index, array<int, 4>> table;
map<int, Info> pooled;
#ifdef PACKET_NERVE
map<int, map<Edge, pair<int, K>>> clients;
#endif
void audit(int m, int a, int c, Info &v) {
  reduce(v.reduced);
  int t = cover(v.reduced);
  int p = pack(v.reduced, 0, t);
  assert(0 < p && p <= t);
  auto &z = table[{bits(a), bits(c), bits(m) - bits(a) - bits(c), t, p,
                   int(v.options.size())}];
  if (z[0]++ == 0)
    z = {1, m, a, c};
}
#ifdef PACKET_TRIM
static int total;
// One prefix meets all neighbours. This property persists after deletions.
static void withdraw(int mode, int m, int a, int c, map<Edge, K> &clients) {
  ++total;
  size_t prev;
  do {
    prev = clients.size();
    for (auto it = clients.begin(); it != clients.end();) {
      auto &v = it->first;
      bool safe = false;
      for (K x : v) {
        bool ok = true;
        for (auto &row : clients) {
          auto &w = row.first;
          if (!binary_search(w.begin(), w.end(), x) && hit(v, w)) {
            ok = false;
            break;
          }
        }
        if (ok) {
          safe = true;
          break;
        }
      }
      if (safe)
        it = clients.erase(it);
      else
        ++it;
    }
  } while (prev > clients.size());
  for (auto &[e, x] : clients) {
    cout << mode << " " << m << " " << a << " " << c << " " << x;
    for (K t : e)
      cout << " " << t;
    cout << "\n";
  }
}
#endif
void compare(int mode, int m, const vector<Row> &R) {
  int n = R.size(), all = (1 << bits(m)) - 1;
  vector<vector<K>> proj(all + 1, vector<K>(n));
  for (int i = 0; i < n; i++) {
    auto u = R[i].word;
    for (int k = 1; k <= all; k *= 2) {
      assert(u);
      for (int j = 0; j < k; j++)
        proj[k + j][i] = proj[j][i] | (u & -u);
      u &= u - 1;
    }
    assert(!u);
  }
  for (int c = 1; c < all; c++) {
    map<K, vector<int>> winners;
    for (int i = 0; i < n; i++) {
      auto &v = winners[proj[c][i]];
      if (!v.empty() && R[i].bill[mode] > R[v.back()].bill[mode])
        continue;
      if (!v.empty() && R[i].bill[mode] < R[v.back()].bill[mode])
        v.clear();
      v.push_back(i);
    }
    for (int a = all ^ c; a; a = (a - 1) & (all ^ c)) {
#ifdef PACKET_TRIM
      map<Edge, K> block;
#else
      Info I;
#endif
      for (auto &[x, Q] : winners) {
        Edge e;
        for (int i : Q)
          e.push_back(proj[a][i]);
        sort(e.begin(), e.end());
        e.erase(unique(e.begin(), e.end()), e.end());
#if defined(PACKET_TRIM)
        block.emplace(e, x);
#elif defined(PACKET_NERVE)
        clients[spread(a, m)].try_emplace(e, m, x);
#else
        I.options.insert(e.begin(), e.end());
        I.reduced.push_back(move(e));
#endif
      }
#if defined(PACKET_TRIM)
      withdraw(mode, m, spread(a, m), spread(c, m), block);
#elif !defined(PACKET_NERVE)
      int A = spread(a, m);
      audit(m, A, spread(c, m), I);
      auto &P = pooled[A];
      P.options.insert(I.options.begin(), I.options.end());
      for (auto &e : I.reduced)
        P.reduced.push_back(move(e));
      if (P.reduced.size() > 256)
        reduce(P.reduced);
#endif
    }
  }
}
int main() {
  int m;
  Row r;
  map<int, vector<Row>> data;
  while (cin >> m >> r.word >> r.bill[0] >> r.bill[1]) {
    r.bill[2] = 0;
    data[m].push_back(r);
  }
  assert(data.size() == 412);
  for (int mode = 0; mode < 3; mode++) {
    table.clear();
    pooled.clear();
    for (auto &[M, R] : data)
      if (bits(M) >= 2)
        compare(mode, M, R);
#if defined(PACKET_TRIM)
    assert(total == 34442);
    total = 0;
    if (mode == 1)
      break;
#elif defined(PACKET_NERVE)
    for (auto &[A, P] : clients)
      for (auto &[e, mc] : P) {
        cout << mode << " " << A << " " << mc.first << " " << mc.second;
        for (auto x : e)
          cout << " " << x;
        cout << "\n";
      }
    clients.clear();
    if (mode == 1)
      break;
#else
    for (auto &[A, P] : pooled)
      audit(A, A, 0, P);
    for (auto &[k, z] : table) {
      cout << mode;
      for (int x : k)
        cout << " " << x;
      for (int x : z)
        cout << " " << x;
      cout << "\n";
    }
#endif
    cout.flush();
  }
}
