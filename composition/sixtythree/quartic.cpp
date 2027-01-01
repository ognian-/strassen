#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <cstdio>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
using W = array<int, 8>;
const int n = 1107;
using Row = array<int, 3>;
using Edge = pair<int, int>;
using Graph = vector<Edge>;
map<Edge, vector<Row>> TR;
vector<W> words;
vector<Edge> edges;
void prep() {
  map<W, int> id;
  for (int k = 0; k < 6561; ++k) {
    int x = k;
    W v;
    for (int j = 7; j >= 0; --j)
      v[j] = x % 3 - 1, x /= 3;
    if (accumulate(v.begin(), v.end(), 0))
      continue;
    id[v] = words.size();
    words.push_back(v);
  }
  for (int i = 0; i < 8; i++)
    for (int j = i + 1; j < 8; j++) {
      edges.emplace_back(i, j);
      for (W w : words)
        if (w[i] == 1 && w[j] == -1) {
          Row r;
          for (int t = 0; t < 3; ++t) {
            w[i] = 1 - t;
            w[j] = t - 1;
            r[t] = id.at(w);
          }
          TR[{i, j}].push_back(r);
        }
      assert((TR[{i, j}].size() == 141));
    }
}

// Relabeling is only a way to remove identical lists under actual permutations.
#include <bit>
#include <set>
#include <string>
using Mask = bitset<n>;
using namespace std;
Graph relabel(const Graph &g) {
  int d[8] = {}, mult[8][8] = {};
  for (auto [i, j] : g) {
    d[i]++;
    d[j]++;
    mult[i][j]++;
    mult[j][i]++;
  }
  array<array<int, 9>, 8> keys = {};
  array<int, 8> p;
  for (int i = 0; i < 8; i++) {
    p[i] = i;
    keys[i][0] = d[i];
    int h = 1;
    for (int j = 0; j < 8; j++)
      if (mult[i][j])
        keys[i][h++] = 16 * mult[i][j] + d[j];
    sort(keys[i].begin() + 1, keys[i].begin() + h);
  }
  sort(p.begin(), p.end(), [&](int i, int j) {
    return keys[i] != keys[j] ? keys[i] > keys[j] : i < j;
  });
  int inv[8];
  for (int i = 0; i < 8; i++)
    inv[p[i]] = i;
  Graph h;
  for (auto [i, j] : g)
    h.emplace_back(minmax(inv[i], inv[j]));
  sort(h.begin(), h.end());
  return h;
}

constexpr int DEN = 27720;
int loss(const Graph &g) {
  int d[8] = {}, av[12] = {};
  int L[12] = {0, 19, 35, 45, 52, 55, 55, 55, 55, 55, 55, 55};
  for (int j = 0, s = 0; j < 12; j++) {
    s += L[j];
    av[j] = DEN * s / (j + 1);
  }
  for (auto [i, j] : g) {
    ++d[i];
    ++d[j];
  }
  int ans = 0;
  for (auto e : g)
    ans += av[int(g.size()) - d[e.first] - d[e.second] +
              count(g.begin(), g.end(), e)];
  return ans;
}

map<Edge, Mask> avoid;
struct Active {
  int sites, cap, dim;
  Mask visible, full;
  vector<vector<int>> slices;
};
vector<Active> tests;
void prepare() {
  prep();
  for (auto e : edges) {
    Mask t;
    for (int i = 0; i < n; ++i)
      t.set(i, words[i][e.first] + words[i][e.second] != 0);
    avoid[e] = t;
  }
  int dim[9] = {0, 0, 1, 1, 2, 3, 6, 11, 23};
  for (int t = 3; t <= 8; ++t)
    for (int mask = 0; mask < 256; ++mask)
      if (popcount(unsigned(mask)) == t) {
        Active a{mask, 0, dim[t], {}, {}, {}};
        map<int, vector<int>> groups;
        for (int i = 0; i < n; i++) {
          int sum = 0, k = 0, r = 0;
          for (int u = 0; u < 8; u++)
            if (mask >> u & 1) {
              sum += words[i][u];
              k += abs(words[i][u]);
            } else
              r = 3 * r + words[i][u] + 1;
          if (sum || (t == 3 && !k))
            continue;
          groups[r].push_back(i);
          a.visible.set(i);
          if (k == accumulate(words[i].begin(), words[i].end(), 0,
                              [](int s, int y) { return s + abs(y); }))
            a.full.set(i);
        }
        for (auto &row : groups)
          a.slices.push_back(row.second);
        a.cap = dim[t] * int(a.slices.size());
        tests.push_back(a);
      }
}

// Every word outside all cone slices needs some balanced active reading.
// If just one non-cone is available, a reversed pair supported entirely
// on its active sites has proportional readings, even for several products.
bool cover(Mask miss, int qty, int need) {
  if (int(miss.count()) > qty * 51 || need > qty * 51)
    return false;
  if (miss.none())
    return true;
  if (qty == 0)
    return false;
  int f = 0;
  while (!miss[f])
    ++f;
  for (auto &t : tests)
    if (t.visible[f] && t.cap + (qty - 1) * 51 >= need) {
      if (qty == 1) {
        if ((miss & ~t.visible).any() || (miss & t.full).any())
          continue;
        bool pass = true;
        for (auto &s : t.slices) {
          int count = 0;
          for (int u : s)
            count += miss[u];
          if (count > t.dim) {
            pass = false;
            break;
          }
        }
        if (pass)
          return true;
      } else if (cover(miss & ~t.visible, qty - 1, need - t.cap))
        return true;
    }
  return false;
}

// An upper rank from the incidence pattern. Every nonzero minor
// gives a matching. The bipartite graph includes repeated rows.
struct Assignment {
  vector<Row> edges;
  vector<int> assigned, visited;
  int iter = 0;
  bool augment(int i) {
    if (visited[i] == iter)
      return false;
    visited[i] = iter;
    for (int j : edges[i])
      if (assigned[j] == -1) {
        assigned[j] = i;
        return true;
      }
    for (int j : edges[i])
      if (augment(assigned[j])) {
        assigned[j] = i;
        return true;
      }
    return false;
  }
  void add(Row t) { edges.push_back(move(t)); }
  int deficit() {
    visited.assign(edges.size(), 0);
    assigned.assign(n, -1);
    int x = n;
    for (int i = 0; i < int(edges.size()) && x; i++) {
      iter++;
      x -= augment(i);
    }
    return x;
  }
};
int hall(const Graph &g) {
  Assignment a;
  for (auto e : g)
    for (auto t : TR[e])
      a.add({t[0], t[1], t[2]});
  return a.deficit();
}

// A lower rank from disjoint earlier purchases, including nonzero
// charges on the smaller active space. Keep the three-column order.
int central(int m, int j) {
  if (m == 0)
    return j == 0;
  return central(m - 1, j - 1) + central(m - 1, j) + central(m - 1, j + 1);
}
int coeff[9][17];
using Slice = vector<array<int, 3>>;
map<array<int, 3>, Slice> sliceID;
const Slice &slice(int mask, int shift, Edge e) {
  int x = e.first, y = e.second;
  array<int, 3> key{mask, shift, 8 * x + y};
  if (!sliceID.count(key)) {
    // Restrict all inactive sites to zero. Use base-three labels.
    Slice s;
    int p[8];
    p[0] = 1;
    for (int i = 1; i < 8; i++)
      p[i] = 3 * p[i - 1];
    int a = mask ^ (1 << x) ^ (1 << y);
    auto loop = [&](auto &&self, int u, int sum, int idx) -> void {
      if (!u) {
        if (sum == shift)
          s.push_back({idx + 2 * p[x], idx + p[x] + p[y], idx + 2 * p[y]});
        return;
      }
      int i = countr_zero(unsigned(u));
      for (int d = 0; d < 3; d++)
        self(self, u ^ (1 << i), sum + d - 1, idx + d * p[i]);
    };
    loop(loop, a, 0, 0);
    sliceID[key] = move(s);
  }
  return sliceID.at(key);
}
struct Block {
  Row t;
  int mult;
};
int charge(int mask, int j, const Graph &g) {
  if (g.empty())
    return 0;
  int m = popcount(unsigned(mask));
  if (g.size() == 1)
    return coeff[m - 2][j + 8];
  // Iterated erasure of blocks having enough private pivots.
  static int cnt[6561] = {}; // Restored to zero by removing every block.
  vector<Block> B;
  for (auto it = g.begin(); it != g.end();) {
    auto end = find_if(it, g.end(), [&](Edge e) { return *it != e; });
    for (auto s : slice(mask, j, *it)) {
      B.push_back({s, int(end - it)});
      for (int i : s)
        cnt[i]++;
    }
    it = end;
  }
  int rank = 0;
  for (;;) {
    int best = -1, dim = -1;
    for (int i = 0; i < int(B.size()); i++) {
      auto [t, k] = B[i];
      int a = cnt[t[0]] == 1, b = cnt[t[1]] == 1, c = cnt[t[2]] == 1;
      int hit = min(k, a + b + c);
      if (k == 2 && a && c && !b)
        hit = 1;
      if (hit > dim) {
        best = i;
        dim = hit;
      }
      if (hit == k)
        break;
    }
    if (best < 0)
      return rank;
    rank += dim;
    for (int i : B[best].t)
      --cnt[i];
    B[best] = B.back();
    B.pop_back();
  }
}
int separated(const Graph &g) {
  int sites = 0;
  for (auto [i, j] : g)
    sites |= (1 << i) | (1 << j);
  int m = popcount(unsigned(sites)), N = g.size(), all = (1 << N) - 1;
  int dis[11] = {};
  for (int h = 0; h < N; h++) {
    auto [i, j] = g[h];
    for (int k = 0; k < N; k++) {
      auto [x, y] = g[k];
      if (i != x && i != y && j != x && j != y)
        dis[h] |= 1 << k;
    }
  }
  int answer = 0;
  for (int j = 0; j <= min(m, 8 - m); j++) {
    int maxloss[2048] = {};
    int costs[11][2048] = {};
    for (int h = 0; h < N; h++) {
      auto [x, y] = g[h];

      for (int f = dis[h]; f; f = (f - 1) & dis[h]) {
        Graph z;
        for (int k = 0; k < N; k++)
          if ((f >> k) & 1)
            z.push_back(g[k]);
        costs[h][f] = charge(sites ^ (1 << x) ^ (1 << y), j, z);
      }
    }
    for (int b = 1; b <= all; b++)
      for (int h = 0; h < N; h++)
        if ((b >> h) & 1)
          maxloss[b] =
              max(maxloss[b], maxloss[b ^ (1 << h)] + costs[h][b & dis[h]]);
    int gap = coeff[m][8 + j] - N * coeff[m - 2][8 + j] + maxloss[all];
    answer += (1 + (j > 0)) * coeff[8 - m][8 + j] * max(0, gap);
  }
  return answer;
}
// Incidence of a non-cone span with earlier disjoint cone spans.
struct Candidate {
  int i, budget;
};
bool private_fit(Mask miss, const Active &t) {
  if ((miss & ~t.visible).any() || (miss & t.full).any())
    return false;
  for (auto &s : t.slices) {
    int count = 0;
    for (int u : s)
      count += miss[u];
    if (count > t.dim)
      return false;
  }
  return true;
}
int price(const Graph &g, Mask miss, int need, int qty) {
  if (qty == 0)
    return need > 0 ? 0 : 1;
  if (need > 51 * qty)
    return 0;
  if (qty == 3)
    return 1;
  vector<Candidate> c;
  for (int i = 0; i < int(tests.size()); i++) {
    auto &t = tests[i];
    if (t.cap + (qty - 1) * 51 < need)
      continue;
    if (qty == 1 && !private_fit(miss, t))
      continue;
    Graph h;
    for (auto e : g)
      if (!(t.sites >> e.first & 1) && !(t.sites >> e.second & 1))
        h.push_back(e);
    int limit = t.cap - t.dim * charge(255 ^ t.sites, 0, h);
    if (limit + (qty - 1) * 51 < need)
      continue;
    if (qty == 1)
      return 1;
    c.push_back({i, limit});
  }
  if (qty == 1)
    return 0;
  for (auto [i, b] : c)
    for (auto [j, d] : c) {
      if (j < i || b + d < need)
        continue;
      const auto &u = tests[i];
      const auto &v = tests[j];
      if (!private_fit(miss & ~u.visible, v) ||
          !private_fit(miss & ~v.visible, u))
        continue;
      if ((u.sites & v.sites) == 0) {
        int hit =
            u.dim * v.dim * coeff[8 - popcount(unsigned(u.sites | v.sites))][8];
        if (min(max(b, hit) + v.cap, max(d, hit) + u.cap) - hit < need)
          continue;
      }
      return 1;
    }
  return 0;
}

// Exact arithmetic in Z[q]/(q^4+1). The absolute coordinate bound
// prevents overflow at every row update. Charge one rank unconditionally
// to any row we give up on, so cutoffs can only weaken exclusion.
using Z = long long;
constexpr Z LIMIT = 1 << 20;
struct Value {
  Z a = 0, b = 0, c = 0, d = 0;
  bool empty() const { return !(a || b || c || d); }
  bool small() const {
    return abs(a) <= LIMIT && abs(b) <= LIMIT && abs(c) <= LIMIT &&
           abs(d) <= LIMIT;
  }
  Value operator*(Value w) const {
    auto [e, f, g, h] = w;
    return {a * e - b * h - c * g - d * f, a * f + b * e - c * h - d * g,
            a * g + b * f + c * e - d * h, a * h + b * g + c * f + d * e};
  }
  Value operator-(Value x) const {
    return {a - x.a, b - x.b, c - x.c, d - x.d};
  }
  Value div(Z k) const { return {a / k, b / k, c / k, d / k}; }
  Z factor(Z h) const { return gcd(gcd(gcd(gcd(h, a), b), c), d); }
  bool unit() const { return abs(a) + abs(b) + abs(c) + abs(d) == 1; }
  Value conj() const { return {a, -d, -c, -b}; }
};
Value root[8] = {{1},  {0, 1},  {0, 0, 1},  {0, 0, 0, 1},
                 {-1}, {0, -1}, {0, 0, -1}, {0, 0, 0, -1}};
struct Exact {
  using Sparse = vector<pair<int, Value>>;
  Sparse pivot[n];
  vector<int> inserted;
  Value w[n];
  unsigned long long mask[18] = {};
  int first = 18, ignored = 0;
  void put(int i, Value v) {
    w[i] = v;
    if (!v.empty()) {
      mask[i >> 6] |= 1ULL << (i & 63);
      first = min(first, i >> 6);
    } else
      mask[i >> 6] &= ~(1ULL << (i & 63));
  }
  int next() {
    while (first < 18 && !mask[first])
      ++first;
    return first < 18 ? 64 * first + countr_zero(mask[first]) : -1;
  }
  template <class Fn> void each(Fn use) {
    for (int z = first; z < 18; z++)
      for (auto t = mask[z]; t; t &= t - 1)
        use(64 * z + countr_zero(t));
  }
  void drop() {
    each([&](int h) { w[h] = {}; });
    while (first < 18)
      mask[first++] = 0;
  }
  bool reduce() {
    Z g = 0, large = 0;
    each([&](int h) {
      g = w[h].factor(g);
      large |= !w[h].small();
    });
    if (g > 1) {
      large = 0;
      each([&](int h) {
        w[h] = w[h].div(g);
        large |= !w[h].small();
      });
    }
    return !large;
  }
  void add(const Row &r, int phase) {
    put(r[0], root[0]);
    put(r[1], root[phase]);
    put(r[2], root[(2 * phase) & 7]);
    for (;;) {
      int h = next();
      if (h < 0)
        return;
      Value x = w[h];
      put(h, {});
      auto &p = pivot[h];
      if (p.empty()) {
        inserted.push_back(h);
        bool rot = x.unit();
        Value u = rot ? x.conj() : root[0];
        p.push_back({h, x * u});
        each([&](int k) { p.push_back({k, w[k] * u}); });
        drop();
        return;
      }
      Value y = p[0].second;
      bool scale = !y.unit(), large = false;
      if (scale)
        each([&](int k) {
          w[k] = w[k] * y;
          large |= !w[k].small();
        });
      for (size_t j = 1; j < p.size(); j++) {
        auto [k, v] = p[j];
        Value z = w[k] - x * v;
        put(k, z);
        large |= !z.small();
      }
      if ((scale || large) && !reduce()) {
        ++ignored;
        drop();
        return;
      }
    }
  }
  void rewind(size_t target, int old) {
    while (inserted.size() > target) {
      pivot[inserted.back()].clear();
      inserted.pop_back();
    }
    ignored = old;
  }
  int deficiency() const { return n - int(inserted.size()) - ignored; }
};
struct Branch {
  Edge e;
  vector<int> choices;
};
vector<Branch> branches(const Graph &g) {
  int lab[8] = {0, 1, 2, 3, 4, 5, 6, 7};
  vector<Branch> B;
  for (int m : {3, 1, 2}) {
    Edge prev = {-1, -1};
    for (auto e : g)
      if (count(g.begin(), g.end(), e) == m && e != prev) {
        prev = e;
        int a = lab[e.first], b = lab[e.second];
        vector<int> options;
        if (m == 3)
          options = {7};
        else if (a != b) {
          for (int &v : lab)
            if (v == b)
              v = a;
          options = m == 1 ? vector<int>{1} : vector<int>{3, 5};
        } else
          for (int r = 1; r < 16; r++)
            if (popcount(unsigned(r)) == m)
              options.push_back(r);
        B.push_back({e, options});
      }
  }
  stable_sort(B.begin(), B.end(), [](auto &x, auto &y) {
    return x.choices.size() < y.choices.size();
  });
  return B;
}
struct PhaseCases {
  int smallest = n, skips = 0, representatives = 0;
  vector<int> witness;
  void build(Exact &s, const vector<Branch> &menu, int i, vector<int> &phases) {
    if (i == int(menu.size())) {
      ++representatives;
      skips += s.ignored;
      if (s.deficiency() < smallest) {
        smallest = s.deficiency();
        witness = phases;
      }
      return;
    }
    auto &b = menu[i];
    for (int r : b.choices) {
      size_t cnt = s.inserted.size();
      int older = s.ignored;
      phases.push_back(r);
      for (int t = 0; t < 4; t++)
        if ((r >> t) & 1)
          for (auto hit : TR[b.e])
            s.add(hit, 2 * t + 1);
      build(s, menu, i + 1, phases);
      s.rewind(cnt, older);
      phases.pop_back();
    }
  }
  void run(const Graph &g) {
    Exact s;
    vector<int> phases;
    build(s, branches(g), 0, phases);
  }
};

Mask missing(const Graph &g) {
  Mask m;
  m.set();
  for (auto e : g)
    m &= avoid[e];
  return m;
}
string label(const Graph &g) {
  string s;
  for (auto [i, j] : g) {
    s.push_back('0' + i);
    s.push_back('0' + j);
  }
  return s;
}
struct Record {
  int raw = 0, coarse = 0, fit = 0, assigned = 0, split = 0, budget = 0,
      survive = 0;
  int min_gap = 10000;
  vector<string> audit;
  void process(Graph g, int total) {
    int qty = total - int(g.size());
    Mask miss = missing(g);
    int floor = n - int(g.size()) * 141 + (loss(g) + DEN - 1) / DEN;
    raw++;
    if (floor > 51 * qty || int(miss.count()) > 51 * qty)
      return;
    ++coarse;
    if (!cover(miss, qty, floor))
      return;
    ++fit;
    int a = hall(g);
    if (a > 51 * qty)
      return;
    ++assigned;
    int b = separated(g);
    min_gap = min(min_gap, b);
    int need = max({a, b, floor});
    if (need > 51 * qty)
      return;
    ++split;
    if (!price(g, miss, need, qty))
      return;
    ++budget;
    if (total == 10) {
      PhaseCases v;
      v.run(g);
      int r = price(g, miss, max(v.smallest, need), qty);
      audit.push_back("[\"" + label(g) + "\"," + to_string(a) + "," +
                      to_string(b) + "," + to_string(v.representatives) + "," +
                      to_string(v.skips) + "," + to_string(v.smallest) + "," +
                      to_string(r) + "]");
      survive += r;
    } else {
      audit.push_back("\"" + label(g) + "\"");
      ++survive;
    }
  }
  void print() {
    cout << "{\"stages\":[" << raw << "," << coarse << "," << fit << ","
         << assigned << "," << split << "," << budget << "," << survive
         << "],\"split_min\":" << min_gap << ",\"cases\":[";
    bool sep = false;
    for (auto &row : audit) {
      if (sep)
        cout << ",";
      cout << row;
      sep = true;
    }
    cout << "]}" << flush;
  }
};

// One active edge can rotate. The common ten positions stay fixed.
void check_panel() {
  cout << ",\"panel_bounds\":[";
  for (int i = -1; i < 4; i++) {
    Exact s;
    Graph data = {{0, 1}, {0, 1}, {0, 1}, {0, 2}, {0, 3},
                  {0, 4}, {0, 5}, {1, 2}, {1, 3}, {2, 3}};
    for (int j = 0; j < 10; j++)
      for (auto t : TR[data[j]])
        s.add(t, j < 3 ? 2 * j + 1 : 1);
    if (i >= 0)
      for (auto t : TR[{1, 4}])
        s.add(t, 2 * i + 1);
    if (i != -1)
      cout << ",";
    cout << "[" << s.inserted.size() << "," << s.ignored << "]";
  }
  cout << "]";
}

int main() {
  prepare();
  for (int i = 0; i <= 8; i++)
    for (int j = -8; j <= 8; j++)
      coeff[i][j + 8] = central(i, j);
  set<Graph> gs = {Graph{}};
  cout << "{";
  for (int m = 1; m <= 11; m++) {
    set<Graph> ne;
    for (auto g : gs) {
      Mask miss;
      if (m == 11)
        miss = missing(g);
      for (auto e : edges) {
        if (count(g.begin(), g.end(), e) == 3)
          continue;
        if (m == 11 && (miss & avoid[e]).any())
          continue;
        g.push_back(e);
        ne.insert(relabel(g));
        g.pop_back();
      }
    }
    gs = move(ne);
    if (m < 7)
      continue;
    Record v;
    for (auto &g : gs)
      v.process(g, m == 11 ? 11 : 10);
    if (m > 7)
      cout << ",";
    cout << "\"" << m << "\":";
    v.print();
  }
  check_panel();
  cout << "}" << endl;
}
