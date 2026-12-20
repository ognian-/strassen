#include <unordered_set>
// The Python builder supplies the XIX raw parser and signed supply tables.
// A state includes the actual dependency mask. For the same future,
// a strict superset cannot lower the score or hide a missing name.
#include "projection.h"
using List = vector<M>;
long long reduced = 0, original = 0;
void thin(List &v) {
  compress(v);
#ifdef UNTHINNED
  return;
#endif
  original += v.size();
  List keep;
  for (M e : v) {
    bool seen = false;
    for (M a : keep)
      if ((e & a) == a) {
        seen = true;
        break;
      }
    if (!seen)
      keep.push_back(e);
  }
  swap(v, keep);
  reduced += v.size();
}
int main() {
#include "supply.h"
  vector<vector<List>> wide(h, vector<List>(n));
  vector<unordered_map<long long, List>> common(h);

  for (int id = 0; id < h; id++) {
    auto &a = arms[id];

    auto &sums = common[id];
    for (int u = 0; u < n; u++)
      if (a.deps[u] != absent)
        for (int w = 0; w < n; w++)
          if (a.deps[w] != absent)
            for (int p : {1, -1})
              for (int q : {1, -1})
                sums[p * names[u] + q * names[w]].push_back(a.deps[u] |
                                                            a.deps[w]);
    for (int v = 0; v < n; v++) {
      auto &r = a.reps[v];
      thin(r.two);
      thin(r.three);
      thin(r.both);
      thin(r.doubled);
      thin(r.two_signs);
      auto &four = wide[id][v];
      four = r.three;
      if (a.deps[v]) {
        for (auto &[u, list] : sums) {
          auto it = sums.find(names[v] - u);
          if (it == sums.end())
            continue;
          for (M e : list)
            for (M f : it->second)
              four.push_back(e | f);
        }
      }
      thin(four);
    }
  }
  struct model {
    int t, m, b, x, y;
  } mods[176];
  auto sat = [](int cap, int req) {
    while (req) {
      if (cap % 10 < req % 10)
        return false;
      cap /= 10;
      req /= 10;
    }
    return true;
  };
  for (auto &r : mods)
    cin >> r.t >> r.m >> r.b >> r.x >> r.y;
  using Bits = array<M, 3>;
  struct hashBits {
    size_t operator()(Bits b) const {
      return b[0] + 103301 * b[1] + 47348271 * b[2];
    }
  };
  unordered_map<Bits, int, hashBits> index;
  vector<Bits> raw;
  vector<pair<int, M>> chosen;
  vector<vector<int>> live(h);
  vector<unordered_map<M, int>> rawid(h);
  auto contains = [](Bits b, int i) { return b[i / 64] >> (i % 64) & 1; };
  // Build every downward closed producer state once. For a common live
  // name set, producer identity cannot affect later signed crossings.
  for (int id = 0; id < h; id++) {
    auto &a = arms[id];
    for (int i = 0; i < n; i++)
      if (a.deps[i] != absent)
        live[id].push_back(i);
    sort(live[id].begin(), live[id].end(),
         [&](int i, int j) { return a.deps[i] < a.deps[j]; });
    auto build = [&](auto &self, M m) -> void {
      if (rawid[id].count(m))
        return;
      Bits b = {};
      for (int i : live[id])
        if ((a.deps[i] & m) == a.deps[i])
          b[i / 64] |= M(1) << (i % 64);
      auto q = index.emplace(b, index.size());
      if (q.second)
        raw.push_back(b), chosen.emplace_back(id, m);
      rawid[id][m] = q.first->second;
      for (int i : live[id])
        if (__builtin_popcountll(a.deps[i] & ~m) == 1)
          self(self, m | a.deps[i]);
    };
    build(build, 0);
  }
  assert(index.size() == 348332);

  auto pc = [](Bits a) {
    return __builtin_popcountll(a[0]) + __builtin_popcountll(a[1]) +
           __builtin_popcountll(a[2]);
  };
  auto combine = [](Bits a, Bits b) {
    return Bits{a[0] | b[0], a[1] | b[1], a[2] | b[2]};
  };
  auto inter = [](Bits a, Bits b) {
    return Bits{a[0] & b[0], a[1] & b[1], a[2] & b[2]};
  };
  auto minus = [](Bits a, Bits b) {
    return Bits{a[0] & ~b[0], a[1] & ~b[1], a[2] & ~b[2]};
  };
  auto put = [](Bits &a, int i) { a[i / 64] |= M(1) << (i % 64); };
  auto each = [](Bits a, auto apply) {
    for (int w = 0; w < 3; w++)
      for (M v = a[w]; v; v &= v - 1)
        apply(64 * w + __builtin_ctzll(v));
  };
  vector<vector<int>> labels;
  vector<Bits> words;
  vector<int> tails, plans;
  while (p--) {
    int t, k;
    cin >> t >> k;
    vector<int> r(k);
    Bits w = {};
    for (int &i : r) {
      cin >> i;
      put(w, i);
    }
    if (t > 29)
      continue;
    plans.push_back(labels.size());
    labels.push_back(r);
    words.push_back(w);
    tails.push_back(t);
  }
  sort(plans.begin(), plans.end(), [&](int a, int b) {
    return tails[a] < tails[b] || (tails[a] == tails[b] && a < b);
  });
  vector<vector<int>> book(words.size());
  vector<Bits> pairs(raw.size()), triples(raw.size()), quads(raw.size());
  vector<int> prices(raw.size());
  int rel[173][173][2] = {};
  for (int i = 0; i < 173; i++)
    for (int j = 0; j < 173; j++)
      for (int r = 0; r < 2; r++) {
        auto it = address.find(abs(names[i] + (r ? 1 : -1) * names[j]));
        rel[i][j][r] = it == address.end() ? -1 : it->second;
      }
  auto linked = [&](int id, int i, int j) {
    for (int l : rel[i][j])
      if (l >= 0 && contains(raw[id], l))
        return true;
    return false;
  };
  // Decimal digits in increasing order give the minimum supply arities.
  // Match the largest digit to the largest available arity first.
  int ident[6][6][6] = {};
  for (int k = 0; k <= 5; k++)
    for (int a = 0; a <= k; a++)
      for (int b = 0; b <= k - a; b++) {
        int v = 0;
        for (int j = 0; j < k; j++)
          v = 10 * v + (j < a ? 2 : (j < a + b ? 3 : 4));
        ident[k][a][b] = v;
      }
  int B[44445] = {}, Mincost[44445];
  fill(Mincost, Mincost + 44445, 99);
  for (int x = 0; x < 44445; x++)
    for (auto g : mods)
      if (sat(g.x, x) || sat(g.y, x))
        B[x] = max(B[x], g.b);
  auto need = [&](int id, Bits d) {
    int k = pc(d);
    if (k > 5)
      return -1;
    if (pc(minus(d, quads[id])))
      return -1;
    int a = pc(inter(d, pairs[id])), b = pc(inter(d, triples[id]));
    return ident[k][a][b];
  };
  auto setup = [&](int id) {
    auto [i, m] = chosen[id];
    int cost = __builtin_popcountll(m);
    prices[id] = cost;
    assert(pc(raw[id]) == 8 + cost);
    if (cost > 21)
      return;
    auto fit = [&](const List &v) {
      for (M e : v)
        if ((m & e) == e)
          return true;
      return false;
    };
    for (int j = 0; j < n; j++)
      if (!contains(raw[id], j)) {
        if (fit(arms[i].reps[j].two))
          put(pairs[id], j);
        else if (fit(arms[i].reps[j].three))
          put(triples[id], j);
        else if (!fit(wide[i][j]))
          continue;
        put(quads[id], j);
      }
  };
  int maxprice[44445] = {};
  vector<int> lower;
  for (auto g : mods) {
    int mx, my;
    cin >> mx >> my;
    lower.push_back(mx);
    lower.push_back(my);
    for (int a = 0; a < 44445; a++) {
      if (sat(g.x, a))
        maxprice[a] = max(maxprice[a], g.b - my);
      if (sat(g.y, a))
        maxprice[a] = max(maxprice[a], g.b - mx);
    }
  }
  struct Entry {
    int r, x, code;
    Bits d;
  };
  long long tests = 0, passed = 0, unique0 = 0, nums[32][6] = {};
  // Only one arm must be cheap. Keep both orientations. The other
  // arm will use the complete per-suffix index in book.
  vector<array<int, 3>> records;
  long long armhits[32][6] = {};
  for (int id = 0; id < int(raw.size()); id++) {
    setup(id);
    int cost = prices[id];
    if (cost > 21)
      continue;
    vector<Entry> good;
    for (int r : plans) {
      int x = cost + tails[r];
      if (x > 29)
        break;
      auto d = minus(words[r], raw[id]);
      int k = pc(d);
      if (k > 5)
        continue;
      int c = need(id, d);
      if (c < 0 || !B[c])
        continue;
      // Five names on four gates force two distinct labels on at least
      // one gate. Its local correction is a live signed sum or difference.
      if (k == 5) {
        bool ok = false;
        each(d, [&](int i) {
          each(d, [&](int j) {
            if (j < i && linked(id, i, j))
              ok = true;
          });
        });
        if (!ok)
          continue;
      }
      Mincost[c] = min(Mincost[c], x);
      if (x > maxprice[c])
        continue;
      good.push_back({r, x, c, d});
      book[r].push_back(id);
      nums[x][k]++;
    }
    for (int i = 0; i < int(good.size()); i++) {
      auto a = good[i];
      if (2 * a.x > B[a.code])
        continue;
      for (int j = i; j < int(good.size()); j++) {
        auto b = good[j];
        if (a.x + b.x > B[a.code])
          break;
        if (a.x + b.x > B[b.code])
          continue;
        tests++;
        Bits d = combine(a.d, b.d);
        int c = need(id, d);
        if (c < 0 || a.x + b.x > B[c] || b.x > maxprice[c])
          continue;
        passed++;
        if (pc(d) == 5) {
          bool ok = false;
          each(d, [&](int i) {
            each(d, [&](int j) {
              if (j < i && linked(id, i, j))
                ok = true;
            });
          });
          if (!ok)
            continue;
        }
        unique0++;
        records.push_back({id, a.r, b.r});
        armhits[a.x + b.x - 30][pc(d)]++;
      }
    }
  }

  // Verify the provisional minima independently of every pairing decision.
  int u0 = 0;
  for (auto g : mods) {
    for (int cap : {g.x, g.y}) {
      int mn = 99;
      for (int i = 0; i < 44445; i++)
        if (sat(cap, i))
          mn = min(mn, Mincost[i]);
      assert(mn == lower[u0++] && g.b - mn <= 29);
    }
  }
  cout << index.size() << " " << original << " " << reduced << " " << tests
       << " " << passed << " " << unique0 << endl;
  for (int v : lower)
    cout << v << " ";
  cout << endl;
  for (int i = 22; i <= 29; i++) {
    cout << i << " ";
    for (auto a : nums[i])
      cout << a << " ";
    cout << endl;
  }
  for (int i = 14; i <= 25; i++) {
    cout << i + 30 << " ";
    for (auto a : armhits[i])
      cout << a << " ";
    cout << endl;
  }

  using I = long long;
  struct Slot {
    int x, y, p, id;
  };
  struct Type {
    Slot gate[4];
    int length[8];
  };
  // 11 templates times 16 credit choices times 2 arm projections.
  // Component symbols repeat precisely where a value is shared by
  // construction. A credit identifies its two symbols up to sign.
  Type kind[352];
  for (int j = 0; j < 352; j++) {
    int t = j / 32, m = j / 2 % 16;
    string xx[] = {"abcd", "abcd", "abcd", "abcb", "abca", "abcc",
                   "abcd", "abcd", "abcd", "abcd", "abcd"};
    string yy[] = {"abaa", "abaa", "abab", "abac", "abac", "abac",
                   "abac", "abac", "abcd", "abac", "abcd"};
    string xw[] = {"1123", "1122", "1122", "1121", "1121", "1122",
                   "1123", "1123", "1111", "1121", "1112"};
    string yw[] = {"1111", "1111", "1111", "1112", "1112", "1112",
                   "1112", "1112", "1111", "1111", "1112"};
    auto &g = kind[j];
    int ids[8] = {0, 1, 2, 3, 4, 5, 6, 7};
    for (int i = 0; i < 4; i++) {
      int a = xx[t][i] - 'a', b = 4 + yy[t][i] - 'a';
      g.gate[i] = {a, b, (j % 2 ? yw[t] : xw[t])[i] - '0', i};
      if (j % 2)
        swap(g.gate[i].x, g.gate[i].y);
      if (m >> i & 1) {
        int q = ids[b];
        for (int &r : ids)
          if (r == q)
            r = ids[a];
      }
    }
    fill(g.length, g.length + 8, 9);
    for (auto &d : g.gate) {
      d.x = ids[d.x];
      d.y = ids[d.y];
      g.length[d.x] = min(g.length[d.x], d.p);
    }
  }
  struct Key {
    int k, code;
    int ar[5];
    bool rep[5], local[5], global[5];
    int edges[5];
  };
  bool alltwo[173] = {};

  vector<Bits> double_possible(raw.size());
  for (int id = 0; id < int(raw.size()); id++) {
    auto [who, m] = chosen[id];
    if (prices[id] > 21)
      continue;
    for (int u : live[who])
      if (contains(raw[id], u))
        for (int v : live[who])
          if (u <= v && contains(raw[id], v)) {
            for (int a : {1, -1}) {
              I w = abs(names[u] + a * names[v]);
              if (!w || w % 2)
                continue;
              auto it = address.find(w / 2);
              if (it != address.end()) {
                int j = it->second;
                put(double_possible[id], j);
              }
            }
          }
  }
  for (int i = 0; i < n; i++) {
    alltwo[i] = false;
    if (address.count(2 * abs(names[i])))
      alltwo[i] = true;
    for (int id = 0; id < h; id++)
      for (int u : live[id])
        for (int a : {1, -1}) {
          I w = abs(2 * names[i] + a * names[u]);
          if (w == abs(names[i]))
            continue;
          auto it = address.find(w);
          if (it != address.end() && arms[id].deps[it->second] != absent)
            alltwo[i] = true;
        }
  }
  // A missing name can be the component on EITHER arm. Role b=0
  // matches the local component and corrects the opposite one.
  // Role b=1 uses a local correction. Repeated tags need both signs.
  auto witness = [&](const Key &q, int j) {
    auto &g = kind[j];
    int masks[4] = {}, chosen[8] = {};
    int tags[10], size = 0;
    int avail = 0;
    for (auto d : g.gate) {
      if (g.length[d.x] >= 2)
        avail++;
      if (g.length[d.y] >= 2 && d.x != d.y)
        avail++;
    }
    int cost = 0;
    for (int i = 0; i < q.k; i++) {
      tags[size++] = i;
      if (q.rep[i])
        tags[size++] = i;
      cost += 1 + (q.rep[i] && !q.local[i] && !q.global[i]);
    }
    if (cost > avail)
      return false;
    auto step = [&](auto &self, int k) -> bool {
      if (k == size)
        return true;
      int i = tags[k];
      for (auto d : g.gate)
        for (int b : {0, 1}) {
          if (b && d.x == d.y)
            continue;
          int group = b ? d.y : d.x;
          if (g.length[group] < q.ar[i] || d.p + b < q.ar[i])
            continue;
          if (chosen[group] && chosen[group] != i + 1)
            continue;
          int old = chosen[group], mark = masks[d.id];
          if ((mark >> b) & 1) {
            if (!(q.global[i] || q.local[i]))
              continue;
            if (d.x != d.y) {
              if (b && !q.local[i])
                continue;
              if (!b && !q.global[i])
                continue;
            }
          }
          if (mark && chosen[b ? d.x : d.y] == i + 1 && !q.local[i] &&
              !q.global[i])
            continue;
          chosen[group] = i + 1;
          masks[d.id] |= 1 << b;
          bool ok = true;
          for (auto u : g.gate)
            if (masks[u.id] & 2) {
              int a = chosen[u.x] - 1, v = chosen[u.y] - 1;
              if (a >= 0 && v >= 0 && a != v && !(q.edges[a] >> v & 1)) {
                ok = false;
                break;
              }
            }
          if (ok && self(self, k + 1))
            return true;
          chosen[group] = old;
          masks[d.id] = mark;
        }
      return false;
    };
    return step(step, 0);
  };
  using Perm = array<M, 6>;
  unordered_map<M, Perm> cache0;
  auto project = [&](int id, int r, int s) {
    Bits a = minus(words[r], raw[id]), b = minus(words[s], raw[id]),
         d = combine(a, b);
    int c = need(id, d);
    if (c < 0 || !B[c])
      return Perm{};
    Key q = {};
    q.code = c;
    int ids[5];
    // Lossless key. A leading bit then at most five six-bit fields
    // and five five-bit rows of the local signed sum relation.
    M hash = 1;
    each(d, [&](int i) {
      int u = q.k++;
      ids[u] = i;
      q.ar[u] = contains(pairs[id], i) ? 2 : contains(triples[id], i) ? 3 : 4;
      q.rep[u] = contains(a, i) && contains(b, i);
      q.local[u] = q.rep[u] && contains(double_possible[id], i);
      q.global[u] = q.rep[u] && alltwo[i];
      int z = (q.ar[u] * 2 + q.rep[u]) * 4 + 2 * q.local[u] + q.global[u];
      hash = (hash << 6) | z;
      for (int v = 0; v < u; v++)
        if (linked(id, i, ids[v])) {
          q.edges[u] |= 1 << v;
          q.edges[v] |= 1 << u;
        }
    });
    for (int u = 0; u < q.k; u++)
      hash = (hash << 5) | q.edges[u];
    auto it = cache0.find(hash);
    if (it != cache0.end())
      return it->second;
    Perm out = {};
    for (int j = 0; j < 352; j++) {
      auto t = mods[j / 2];
      if (!sat(j % 2 ? t.y : t.x, c))
        continue;
      if (witness(q, j))
        out[j / 64] |= M(1) << (j % 64);
    }
    cache0.emplace(hash, out);
    return out;
  };

  vector<vector<I>> rawvals(raw.size());
  vector<unordered_set<I>> sums(raw.size());
  auto two = [&](int i, I x) {
    auto &f = sums[i];
    if (f.empty())
      for (auto u : rawvals[i])
        for (auto v : rawvals[i]) {
          f.insert(u + v);
          f.insert(abs(u - v));
        }
    return f.count(abs(x)) != 0;
  };
  vector<int> twice(n, -1);
  for (int i = 0; i < n; i++)
    if (address.count(2 * abs(names[i])))
      twice[i] = address[2 * abs(names[i])];
  for (int j = 0; j < int(raw.size()); j++)
    for (int i = 0; i < n; i++)
      if (contains(raw[j], i))
        rawvals[j].push_back(abs(names[i]));
  long long test[11][8] = {};
  struct Pair {
    I x, y;
    M hit;
    int credit;
  };
  auto solve = [&](int t, int z, int r, int s, int l, int k) {
    test[t][0]++;
    Bits U = raw[l], V = raw[k];
    auto has = [&](Bits b, I x) {
      auto it = address.find(abs(x));
      return it != address.end() && contains(b, it->second);
    };
    auto &L = rawvals[l];
    auto &R = rawvals[k];
    int all = 0;

    M absent = 0;
    I tag[64];
    int sign[64];
    for (int w : {1, -1})
      for (int i : labels[w == 1 ? r : s]) {
        tag[all] = abs(names[i]);
        sign[all] = w;
        if (!contains(U, i) || !contains(V, i))
          absent |= M(1) << all;
        all++;
      }
    assert(all <= 64);
    // Distinguish the raw roots (0), X updates (1), Y updates (2),
    // a second X change (3), alternating update (4) and sum (5).
    constexpr int last_type[] = {3, 1, 1, 2, 2, 4, 5, 5, 0, 0, 4};
    int type[] = {0, 0, t == 8 || t == 10 ? 0 : 1, last_type[t]};
    vector<Pair> options[6][2];
    M unionhits[6][2] = {};
    int maxhit[6][2] = {};
    // Normalize the first component positive. Record every other tag
    // that this pair can also meet using a single signed raw correction.
    auto add = [&](I x, I y, int credit, M hit) {
      if (!x || !y)
        return;
      if (x < 0) {
        x = -x;
        y = -y;
      }
      bool a = has(U, x), b = has(V, y);
      {
        if (!(a || b) && t < 5)
          return;
        for (M d = absent & ~hit; d; d &= d - 1) {
          int j = __builtin_ctzll(d);
          if ((tag[j] == x && has(V, y - sign[j] * x)) ||
              (tag[j] == abs(y) && has(U, x - sign[j] * y)))
            hit |= M(1) << j;
        }
      }

      bool e = b || t == 5 || t == 10 ? two(l, x) : false;
      bool f = t >= 3 && (t != 7 ? two(k, y) : y % 2 == 0 && has(V, y / 2));

      auto emit = [&](int g) {
        options[g][credit >= 0].push_back({x, y, hit, credit});
        unionhits[g][credit >= 0] |= hit;
        maxhit[g][credit >= 0] =
            max(maxhit[g][credit >= 0], __builtin_popcountll(hit));
      };
      if (a && b)
        emit(0);
      if (b && e)
        emit(1);
      if ((t == 3 || t == 4) && a && f)
        emit(2);
      if (t == 0 && b)
        emit(3);
      if ((t == 5 || t == 10) && e && f)
        emit(4);
      if ((t == 6 || t == 7) && f)
        emit(5);
    };
    for (int i = 0; i < all; i++) {

      I x = tag[i], y = x * sign[i];
      add(x, y, i, absent & (M(1) << i));
      if (!(absent >> i & 1))
        continue;

      for (auto h : L)
        for (int w : {-1, 1})
          add(x + w * h, y, -1, M(1) << i);
      for (auto h : R)
        for (int w : {-1, 1})
          add(x, y + w * h, -1, M(1) << i);
    }
    test[t][2]++;
    Pair val[4] = {};
    auto child = [&](Pair a, Pair b, bool ax) {
      if (!a.x || !b.x)
        return true;
      if (ax) {
        if (abs(a.y) != abs(b.y))
          return false;
        return has(U, a.x - (a.y == b.y ? b.x : -b.x));
      }
      return a.x == b.x && has(V, a.y - b.y);
    };
    // Test all known parent-child equalities. An unspecified parent is
    // relaxed, hence a survivor would still need a separate replay.
    auto check = [&](int g) {
      if (g == 0 && t != 8 && t != 10)
        return child(val[0], val[2], true);
      if (g != 3 || !val[3].x)
        return true;
      if (t == 8 || t == 9)
        return true;
      if (t < 6) {
        constexpr int parent[] = {2, 0, 1, 1, 0, 2};
        int par = parent[t];
        if (!child(val[par], val[3], t <= 2))
          return false;
        if (t == 0 && !val[2].x && val[0].x) {
          if (abs(val[0].y) != abs(val[3].y))
            return false;
          return two(l,
                     val[0].x - (val[0].y == val[3].y ? val[3].x : -val[3].x));
        }
        if (t == 5 && !val[2].x && val[0].x)
          return (has(U, val[0].x - val[3].x) && has(V, val[0].y - val[3].y)) ||
                 (has(U, val[0].x + val[3].x) && has(V, val[0].y + val[3].y));
        return true;
      }
      auto a = val[t == 10 ? 0 : 2], b = val[t == 6 || t == 10 ? 1 : 0],
           c = val[3];
      if (!a.x || !b.x)
        return true;
      for (int u : {1, -1})
        for (int v : {1, -1})
          if (c.x == u * a.x + v * b.x && c.y == u * a.y + v * b.y)
            return true;
      return false;
    };
    while (z) {
      int mask = __builtin_ctz(z);
      z &= z - 1;
      int order[] = {2, 0, 1, 3};
      M rem[5] = {};
      int maxreq[5] = {};
      for (int h = 3; h >= 0; h--) {
        int i = order[h];
        maxreq[h] = maxreq[h + 1] + maxhit[type[i]][mask >> i & 1];
        rem[h] = rem[h + 1] | unionhits[type[i]][mask >> i & 1];
      }
      if (absent & ~rem[0])
        continue;
      test[t][3]++;
      auto search = [&](auto &self, int h, M need, M used) -> bool {
        if ((need & ~rem[h]) || __builtin_popcountll(need) > maxreq[h])
          return false;
        if (h == 4)
          return true;
        int i = order[h], c = mask >> i & 1;
        // A padded independent root can be absent, with one accounting
        // credit cancelling its nominal gate cost.
        bool pad = t == 8 || (t == 9 && (i == 1 || i == 3)) ||
                   (t == 10 && i == 2) ||
                   ((t == 0 || t == 1 || t == 4 || t == 5 || t == 7) && i == 1);
        if (!c || pad) {
          val[i] = {};
          if (check(i) && self(self, h + 1, need, used))
            return true;
        }
        for (auto p : options[type[i]][c]) {
          if (c ? bool(used >> p.credit & 1) : !(p.hit & need))
            continue;
          val[i] = p;
          if (!check(i))
            continue;
          if (self(self, h + 1, need & ~p.hit,
                   used | (c ? M(1) << p.credit : 0)))
            return true;
        }
        return false;
      };
      if (search(search, 0, absent, 0)) {
        test[t][4]++;

        return;
      }
    }
  };
  struct Hit {
    int id;
    Perm ok;
  };
  Perm afford[60] = {};
  for (int b = 0; b < 60; b++)
    for (int j = 0; j < 352; j++)
      if (mods[j / 2].b >= b)
        afford[b][j / 64] |= M(1) << (j % 64);
  auto bit_and = [](Perm x, Perm y) {
    for (int i = 0; i < 6; i++)
      x[i] &= y[i];
    return x;
  };
  auto rev = [](Perm x) {
    for (auto &a : x)
      a = ((a & 0x5555555555555555ULL) << 1) |
          ((a & 0xaaaaaaaaaaaaaaaaULL) >> 1);
    return x;
  };
  // Pair the same two suffixes by intersections of the ordered raw
  // state lists. Test the common credit masks before the signed replay.
  unordered_map<M, vector<Hit>> reduced0;
  long long q1 = 0, q2 = 0, q3 = 0, q4 = 0, q5 = 0;
  long long topology[11] = {};
  for (auto [id, r, s] : records) {
    auto v = bit_and(project(id, r, s),
                     afford[2 * prices[id] + tails[r] + tails[s]]);
    if (v == Perm{})
      continue;
    reduced0[(M(r) << 32) | s].push_back({id, v});
    q1++;
  }

  for (auto &[key, active] : reduced0) {
    int r = key >> 32, s = (int)key;
    auto &a = book[r], &b = book[s];
    int i = 0, j = 0;
    Perm allowed = {};
    for (auto &u : active)
      for (int z = 0; z < 6; z++)
        allowed[z] |= u.ok[z];
    while (i < int(a.size()) && j < int(b.size())) {
      if (a[i] < b[j]) {
        i++;
        continue;
      }
      if (a[i] > b[j]) {
        j++;
        continue;
      }
      int v = a[i];
      i++;
      j++;
      q2++;
      auto mask = bit_and(rev(project(v, r, s)), allowed);
      if (mask == Perm{})
        continue;
      q3++;
      for (auto &u : active) {
        if (prices[v] < prices[u.id])
          continue;
        auto ok =
            bit_and(bit_and(mask, u.ok),
                    afford[prices[v] + prices[u.id] + tails[r] + tails[s]]);
        if (ok == Perm{})
          continue;
        q4++;
        for (int t = 0; t < 11; t++) {
          unsigned a = ok[t / 2] >> (32 * (t % 2));
          for (int side = 0; side < 2; side++) {
            int z = 0;
            for (int i = 0; i < 16; i++)
              if (a >> (2 * i + side) & 1)
                z |= 1 << i;
            if (!z)
              continue;
            q5++;
            topology[t]++;
            solve(t, z, r, s, side ? v : u.id, side ? u.id : v);
          }
        }
      }
    }
  }

  cout << q1 << " " << reduced0.size() << " " << q2 << " " << q3 << " " << q4
       << " " << q5 << " " << cache0.size() << endl;
  for (int i = 0; i < 11; i++)
    cout << i << " " << topology[i] << " " << test[i][3] << " " << test[i][4]
         << endl;
  // Force the exact 56-gate witness at the same signed filters.
  int required[2];
  for (int &r : required) {
    int m;
    cin >> m;
    vector<int> req(m);
    for (int &v : req)
      cin >> v;
    r = find(labels.begin(), labels.end(), req) - labels.begin();
    assert(r < int(labels.size()));
  }
  int r = required[0], s = required[1];
  assert(tails[r] == 27 && tails[s] == 28 && prices[0] == 0);
  // The same ordered circuit can charge its fourth addition as a
  // correction on Y, with the X name missing. Retain both interpretations.
  for (int t : {5, 9}) {
    for (int side : {0, 1}) {
      int j = 32 * t + 2 * 11 + side;
      assert((project(0, r, s)[j / 64] >> (j % 64)) & 1);
    }
    auto v = test[t][4];
    solve(t, 1 << 11, r, s, 0, 0);
    assert(test[t][4] == v + 1);
  }
}
