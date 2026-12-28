// Lower bounds for odd orientation routes. See campaign56_itinerary.md.
// All quotient leaves count, including walks using the artificial wrap edge.
// Input sizes here are restricted to at most 16 slots and 30 columns.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <deque>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <unordered_map>
#include <vector>
using namespace std;
using P = array<int8_t, 16>;
using W = uint32_t;
using LL = long long;
int m, d, N, n, r, D, limit, home;
const int R = 50;
W rad[R];
int cod[65536], deg[65536];
vector<vector<int>> chars(1);
map<vector<int>, int> glyph;
vector<int> weight(1);
void load() {
  cin >> m >> d >> N;
  n = 2 * m;
  glyph[vector<int>(d)] = 0;
  for (int i = 0; i < d; i++)
    cin >> rad[i];
  for (int i = 0; i < N; i++) {
    int x, v;
    cin >> x;
    vector<int> a;
    int level = 0;
    bool seen = false;
    int sign = 1;
    for (int j = 0; j < d; j++) {
      cin >> v;
      if (v)
        level = max(level, (int)rad[j]);
      if (v && !seen) {
        sign = v > 0 ? 1 : -1;
        seen = true;
      }
      a.push_back(sign * v);
    }
    if (!glyph.count(a)) {
      glyph[a] = glyph.size();
      chars.push_back(a);
      weight.push_back(level);
    }
    cod[x] = glyph[a];
    deg[x] = level;
  }
}
// The infinite periodic permutation sends i to i+p[i].
struct Node {
  P p;
  int level;
  int to[16], letter[16], origin[16], wind[16];
};
vector<Node> g;
struct hashp {
  size_t operator()(const P &p) const {
    uint64_t a, b;
    memcpy(&a, p.data(), 8);
    memcpy(&b, p.data() + 8, 8);
    return a * 0xa5ad8efc15a07117 + b * 0x9e3779b97f4a7c15;
  }
};
unordered_map<P, int, hashp> idx;
pair<P, int> canonical(P &p) {
  P q = {};
  q[0] = 100;
  int who = 0;
  for (int i = 0; i < n; i++)
    for (int s : {1, -1}) {
      if (s * p[i] > q[0])
        continue;
      int a = i;
      bool win = false;
      for (int j = 0; j < n; j++) {
        int v = s * p[a];
        if (!win && v > q[j])
          break;
        if (v < q[j] || win) {
          q[j] = v;
          win = true;
          who = (i + 1) * s;
        }
        a += s;
        if (a < 0)
          a = n - 1;
        else if (a == n)
          a = 0;
      }
    }
  return {q, who};
}
void net(int cap) {
  g.clear();
  idx.clear();
  g.push_back({{}, 0});
  idx[g[0].p] = 0;
  for (int u = 0; u < (int)g.size(); u++) {
    int c = g[u].level;
    P p = g[u].p;
    for (int i = 0; i < n; i++) {
      int j = (i + 1) % n;
      bool down = p[i] > p[j] + 1;
      if (c == cap && !down) {
        g[u].to[i] = -1;
        continue;
      }
      swap(p[i], p[j]);
      p[i]++;
      p[j]--;
      auto [q, s] = canonical(p);
      int v = idx.try_emplace(q, g.size()).first->second;
      if (v == (int)g.size())
        g.push_back({q, c + (down ? -1 : 1)});
      if (g[v].level != c + (down ? -1 : 1))
        abort();
      g[u].to[i] = v;
      g[u].wind[i] = s;
      W z = 0;
      for (int a = 1; a <= m; a++) {
        int t = (i + a) % n;
        z |= W(1) << ((t + p[t] + n) % n);
      }
      g[u].letter[i] = cod[z];
      g[u].origin[i] = z;
      swap(p[i], p[j]);
      p[i]++;
      p[j]--;
    }
  }
}

using Byte = unsigned char;
using Cost = vector<Byte>;
const int MX = 170;
struct Edge {
  int v;
  int letter;
  int code;
  W ban;
};
vector<vector<Edge>> out;
vector<Cost> loss;
W B[32];

bool restarts;

struct Line {
  int v[32];
  W mask;
};
Line basis[32], raw[MX];
// Test independence over Q, install the new pivot if any. Primitive
// elimination with an explicit size guard before each narrowing.
inline int add(int x) {
  if (!x)
    return -1;
  Line a = raw[x];
  while (a.mask) {
    int i = __builtin_ctz(a.mask);
    if (!B[i]) {
      basis[i] = a;
      B[i] = 1;
      return i;
    }
    auto &b = basis[i];
    long long A = b.v[i], C = a.v[i];
    if (A == 1 && abs(C) == 1) {
      W j = b.mask;
      while (j) {
        int k = __builtin_ctz(j);
        j &= j - 1;
        long long q = a.v[k] - C * b.v[k];
        if (abs(q) > 1000000000)
          abort();
        a.v[k] = q;
        if (!q)
          a.mask &= ~(1u << k);
        else
          a.mask |= 1u << k;
      }
      continue;
    }
    long long g = gcd(A, C);
    A /= g;
    C /= g;
    g = 0;
    long long tmp[32];
    W j = b.mask | a.mask;
    a.mask = 0;
    while (j) {
      int k = __builtin_ctz(j);
      j &= j - 1;
      auto h = A * a.v[k] - C * b.v[k];
      if (h) {
        a.mask |= 1u << k;
        if (g != 1)
          g = gcd(g, h);
      }
      tmp[k] = h;
      a.v[k] = 0;
    }
    j = a.mask;
    if (j && tmp[__builtin_ctz(j)] < 0)
      g = -g;
    while (j) {
      int k = __builtin_ctz(j);
      j &= j - 1;
      auto h = tmp[k] / g;
      if (abs(h) > 1000000000)
        abort();
      a.v[k] = h;
    }
  }
  return -1;
}
using Set = __uint128_t;
Set sym[MX];
struct Hit {
  Set s;
  int u;
  int avail;
  W disabled;
};
constexpr int bits = 21;
vector<Hit> mem;

void setup() {
  D = count_if(rad, rad + d, [](int i) { return i <= r; });
  // Ties are fixed explicitly because column masks refer to this order.
  static bool done;
  if (!done) {
    done = true;
    vector<int> ix(d);
    iota(ix.begin(), ix.end(), 0);
    stable_sort(ix.begin(), ix.end(),
                [](int i, int j) { return rad[i] > rad[j]; });
    if (m == 8)
      ix = {29, 28, 27, 18, 25, 24, 21, 16, 19, 12, 11, 22, 23, 26, 20,
            17, 15, 13, 9,  14, 10, 7,  6,  5,  8,  3,  2,  4,  1,  0};
    if (m == 7)
      ix = {21, 19, 20, 18, 16, 17, 9, 15, 13, 7, 8,
            10, 12, 14, 11, 6,  4,  5, 3,  2,  1, 0};
    assert(int(ix.size()) == d &&
           int(set<int>(ix.begin(), ix.end()).size()) == d);
    for (int j = 1; j < d; j++)
      assert(rad[ix[j - 1]] >= rad[ix[j]]);
    for (int x = 1; x < (int)chars.size(); x++) {
      auto a = chars[x];
      for (int i = 0; i < d; i++)
        chars[x][i] = a[ix[i]];
    }
    sort(rad, rad + d, greater<int>());
  }
  out.clear();
  out.resize(g.size());
  int goalrad = min(r, (int)*max_element(rad, rad + d));
  int lm = 0;
  fill(sym, sym + MX, 0);
  for (auto &a : g)
    for (int i = 0; i < n; i++)
      if (a.to[i] >= 0) {
        int x = a.letter[i];
        if (!x)
          continue;
        if (!sym[x]) {
          assert(lm < 128);
          sym[x] = Set(1) << lm++;
        }
      }
  for (int x = 1; x < (int)chars.size(); x++)
    for (int i = 0; i < d; i++) {
      raw[x].v[i] = chars[x][i];
      if (chars[x][i])
        raw[x].mask |= W(1) << i;
    }
  for (int u = 0; u < (int)g.size(); u++) {
    vector<Edge> &E = out[u];
    for (int i = 0; i < n; i++) {
      int v = g[u].to[i];
      if (v < 0)
        continue;
      int x = g[u].letter[i];
      // track sleep sets of commuting transitions under canonical coordinates
      W rev = 0;
      for (int a = 0; a < n; a++)
        if ((a - i) % m && abs(a - i) != 1 && abs(a - i) != n - 1)
          rev |= 1u << a;
      if (any_of(E.begin(), E.end(),
                 [&](Edge f) { return f.v == v && f.letter == x; }))
        continue;
      E.push_back({v, x, i, rev});
    }
    sort(E.begin(), E.end(), [](Edge a, Edge b) {
      if (weight[a.letter] != weight[b.letter])
        return weight[a.letter] > weight[b.letter];
      return a.v < b.v;
    });
  }
  // least number of low updates among any suffix returning home
  loss.assign(goalrad + 1, Cost(g.size(), 120));
  if (home) {
    for (int k = 0; k <= goalrad; k++) {
      Cost &a = loss[k];
      a[0] = 0;
      deque<int> work = {0};
      while (!work.empty()) {
        int u = work.front();
        work.pop_front();
        for (int i = 0; i < n; i++)
          if (g[u].to[i] >= 0 && a[g[u].to[i]] > a[u]) {
            Edge e{g[u].to[i], 0, 0, 0};
            W z = g[u].origin[i] ^ (W(1) << ((i + g[u].p[i] + n) % n)) ^
                  (W(1) << ((i + 1 + g[u].p[(i + 1) % n] + n) % n));
            int w = deg[z] <= k;
            if (a[e.v] > a[u] + w) {
              a[e.v] = a[u] + w;
              if (w)
                work.push_back(e.v);
              else
                work.push_front(e.v);
            }
          }
      }
    }
  }
}
// Constrained connected component on actual line orders. Retain the frame
// (image of position zero and the sign) so the wall never moves.
void active() {
  vector<int> visited(g.size() * 2 * n);
  vector<int> q;
  int stamp = 0;
  vector<Line> all(raw, raw + MX);
  int start = d - D;
  for (int h = 0; h <= r; h++) {
    int hi = d;
    while (hi > start && rad[hi - 1] < h)
      hi--;
    if (hi == start)
      continue;
    for (int x = 1; x < (int)chars.size(); x++) {
      for (int j = hi; j < d; j++) {
        raw[x].v[j] = 0;
        raw[x].mask &= ~(1u << j);
      }
    }

    int winner = 0;
    for (int k = 1; k <= m && !winner; k++) {
      for (int a = 1; a < 1 << m; a++) {
        if (__builtin_popcount(a) != k)
          continue;
        q.clear();
        q.push_back(0);
        visited[0] = ++stamp;
        int rem = hi - start;
        bool some[MX] = {};
        for (size_t t = 0; t < q.size() && rem; t++) {
          int w = q[t], u = w / (2 * n), z = (w / 2) % n, s = w % 2 ? -1 : 1;
          auto &node = g[u];
          for (int i = 0; i < n; i++) {
            int v = node.to[i];
            if (v < 0)
              continue;
            int x = node.letter[i], j = (z + s * i - (s < 0) + 2 * n) % n;
            if (j == n - 1 || (weight[x] >= h && !(a >> (j % m) & 1)))
              continue;
            if (x && !some[x]) {
              some[x] = true;
              if (add(x) >= 0 && !--rem)
                break;
            }
            int wind = node.wind[i];
            int y = (z + s * (abs(wind) - 1) + n) % n;
            int l = 2 * (v * n + y) + ((wind > 0 ? 1 : -1) != s);
            if (visited[l] != stamp) {
              q.push_back(l);
              visited[l] = stamp;
            }
          }
        }

        fill(B, B + 32, 0);
        if (!rem) {
          winner = a;
          break;
        }
      }
    }
    assert(winner);
    cout << "active " << h << " " << hi - start << " " << winner << "\n";
  }
  copy(all.begin(), all.end(), raw);
}

// Distances in the chosen projection.
vector<int> places, led;
unordered_map<uint64_t, int> ids;
struct Flat {
  array<int, 64> edge;
  vector<Byte> finish;
};
vector<Flat> flats;
int lut[MX], gsize, stride, rankhi;
vector<int> use;
vector<Byte> travel;
int distbound(int id, int u) {
  if (!id)
    return home ? g[u].level : 0;
  const Byte *left = travel.data() + size_t(u) * stride;
  const Byte *right = flats[id].finish.data();
  Byte val = 240;
  for (int k = 0; k < stride; k++)
    val = min<Byte>(val, Byte(left[k] + right[k]));
  return val;
}
// A flat consists of all projected readings spanned so far. A new
// projected row has to belong to a larger flat. Store the exact price
// after the next useful observation, indexed by its location.
int lattice(int remaining) {
  if (!remaining)
    return 0;
  uint64_t cl = 0;
  for (unsigned i = 0; i < use.size(); i++) {
    int j = add(use[i]);
    if (j >= 0)
      B[j] = 0;
    else
      cl |= 1ull << i;
  }
  int id = flats.size();
  auto [it, ok] = ids.try_emplace(cl, id);
  if (!ok)
    return it->second;
  flats.emplace_back();
  for (unsigned i = 0; i < use.size(); i++) {
    int v = id;
    if (!(cl >> i & 1)) {
      int j = add(use[i]);
      assert(j >= 0);
      v = lattice(remaining - 1);
      B[j] = 0;
    }
    flats[id].edge[i] = v;
  }
  flats[id].finish.assign(stride, 120);
  for (int i = 0; i < gsize; i++) {
    int h = flats[id].edge[led[i]];
    if (h != id)
      flats[id].finish[i] = distbound(h, places[i]);
  }
  return id;
}
long long colarg;
int project(int h) {
  fill(lut, lut + MX, -1);
  use.clear();
  ids.clear();
  flats.clear();
  places.clear();
  led.clear();
  flats.emplace_back();
  vector<Line> keep(raw, raw + MX);
  int start = d - D, high = d;
  while (high > start && rad[high - 1] < h)
    high--;
  int nh = high;
  while (nh > start && rad[nh - 1] == h)
    nh--;
  W removed = (((1u << (high - nh)) - 1) & ~W(colarg)) << nh;
  rankhi = high - start - __builtin_popcount(removed);
  set<pair<int, int>> pairs;
  for (int u = 0; u < (int)g.size(); u++)
    for (auto e : out[u]) {
      int x = e.letter;
      if (weight[x] < h)
        continue;
      if (lut[x] == -1) {
        lut[x] = use.size();
        use.push_back(x);
        for (int i = 0; i < d; i++)
          if (i >= high || ((removed >> i) & 1)) {
            raw[x].v[i] = 0;
            raw[x].mask &= ~(W(1) << i);
          }
      }
      if (!raw[x].mask) {
        lut[x] = -1;
        use.pop_back();
        continue;
      }
      pairs.emplace(e.v, lut[x]);
    }
  assert(use.size() <= 64);
  for (auto [v, x] : pairs) {
    places.push_back(v);
    led.push_back(x);
  }
  gsize = places.size();
  stride = (gsize + 31) / 32 * 32;
  travel.assign(g.size() * stride, 100);
  // Compute distances to all high projections 64 destinations at a time.
  // Lane k records the minimum number of adjacent swaps to its destination.
  for (int first = 0; first < gsize; first += 64) {
    vector<uint64_t> seen(g.size()), next(g.size());
    for (int j = first; j < min(first + 64, gsize); j++)
      seen[places[j]] |= 1ull << (j - first);
    for (unsigned u = 0; u < g.size(); u++)
      for (uint64_t a = seen[u]; a; a &= a - 1)
        travel[size_t(u) * stride + first + __builtin_ctzll(a)] = 0;
    for (int cost = 1; cost <= 2 * r; cost++) {
      bool changed = false;
      for (unsigned u = 0; u < g.size(); u++) {
        auto x = seen[u];
        for (auto e : out[u])
          x |= seen[e.v];
        next[u] = x;
        if (x == seen[u])
          continue;
        changed = true;
        for (uint64_t a = x ^ seen[u]; a; a &= a - 1)
          travel[size_t(u) * stride + first + __builtin_ctzll(a)] = cost;
      }
      seen.swap(next);
      if (!changed)
        break;
    }
    for (unsigned u = 0; u < g.size(); u++)
      assert(__builtin_popcountll(seen[u]) == min(64, gsize - first));
  }

  if (restarts)
    for (unsigned u = 0; u < g.size(); u++)
      for (int k = 0; k < gsize; k++)
        travel[u * stride + k] = min(travel[u * stride + k], travel[k]);
  int startid = lattice(rankhi);
  copy(keep.begin(), keep.end(), raw);
  return startid;
}

static bool tighten = false;
static vector<pair<int,int>> path;

bool search(int dep, int u, int need, W asleep, int mask, int low, Set seen) {

  if (!need)
    return true;
  int left = limit - dep, spare = left - need;

  if (home) {
    if (loss[low][u] > spare)
      return 0;
    int free = 0;
    for (int j = low + 1; j < (int)loss.size(); j++) {
      for (int i = 0; i < d; i++)
        if (rad[i] == j && !B[i])
          free++;
      if (loss[j][u] > spare + free)
        return 0;
    }
  }
  uint64_t hash = (uint64_t)seen * 0x9e3779b97f4a7c15ull +
                  (uint64_t)(seen >> 64) * 0xa5ad8efc15a07117ull +
                  (uint64_t)u * 0x434457d6850f7733ull;
  auto &mt = mem[hash >> (64 - bits)];
  if (mt.u == u && mt.s == seen && mt.avail >= left && !(mt.disabled & ~asleep))
    return 0;
  mt = {seen, u, left, asleep};

  for (auto e : out[u]) {
    int i = e.code;
    W v = 1u << i;
    if (asleep & v)
      continue;
    int next =
        (mask && lut[e.letter] >= 0) ? flats[mask].edge[lut[e.letter]] : mask;
    if (distbound(next, e.v) >= left)
      continue;
    int q = (seen & sym[e.letter]) ? -1 : add(e.letter);
    if (q < 0 && !spare)
      continue;
    int l = low;
    if (q >= 0 && home) {
      l = 99;
      for (int j = 0; j < d; j++)
        if (!B[j] && l > rad[j])
          l = rad[j];
      l--;
    }

    int ornt = g[u].wind[i], z = abs(ornt) - 1, s = ornt > 0 ? 1 : -1;
    W w = asleep & e.ban, a = 0;
    while (w) {
      int i = __builtin_ctz(w);
      w &= w - 1;
      int j = (s * (i - z) - (s < 0) + 2 * n) % n;
      // An ascent cannot slide across a visit to the cap. The earlier
      // order must be legal at every intermediate permutation.
      if (g[e.v].to[j] >= 0)
        a |= 1u << j;
    }
    bool ret =
        search(dep + 1, e.v, need - (q >= 0), a, next, l, seen | sym[e.letter]);
    if (q >= 0)
      B[q] = 0;
    if (ret) {
      if (tighten)
        path.emplace_back(i, ornt);
      return 1;
    }
    asleep |= v;
  }
  if (restarts && u && search(dep, 0, need, 0, mask, low, seen))
    return 1;
  return 0;
}
// Input requests: cap, mode (0 open, 1 home, 2 reset, 3 support),
// first layer retained in the projection, its kept mask, and tested price.
int main(int argc, char **argv) {
  tighten = argc == 2 && !strcmp(argv[1], "--tighten");
  assert(argc == 1 || tighten);
  load();
  int cached = -1, mode, h;
  while (cin >> r >> mode >> h >> colarg >> limit) {
    if (cached != r) {
      net(r);
      cached = r;
    }
    home = mode == 1;
    restarts = mode == 2;
    setup();
    cout << "case " << m << " " << r << " " << D << " " << mode << " "
         << g.size() << endl;
    if (mode == 3) {
      active();
      continue;
    }
    int startid = project(h);
    cout << "projection " << rankhi << " " << use.size() << " " << gsize << " "
         << flats.size() << " " << distbound(startid, 0) << endl;
    // A full path in the quotient would invalidate the lower certificate.
    if (max(D + int(m % 2 == 0), distbound(startid, 0)) > limit) {
      cout << "excluded\n";
      continue;
    }
    if (tighten)
      assert(!restarts);
    for (;;) {
      mem.assign(1 << bits, Hit{});
      path.clear();
      bool found = search(0, 0, D, 0, startid, 0, 0);
      if (!tighten) {
        cout << (found ? "attained" : "excluded") << endl;
        break;
      }
      if (!found) {
        cout << "excluded " << limit << endl;
        break;
      }
      cout << "candidate " << limit;
      for (auto it = path.rbegin(); it != path.rend(); ++it)
        cout << " " << it->first << "." << it->second;
      cout << endl;
      limit -= home ? 2 : 1;
      if (max(D + int(m % 2 == 0), distbound(startid, 0)) > limit) {
        cout << "excluded " << limit << endl;
        break;
      }
    }
  }
}
