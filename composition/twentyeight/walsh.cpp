#include <cstdlib>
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

    plans.push_back(labels.size());
    labels.push_back(r);
    words.push_back(w);
    tails.push_back(t);
  }
  sort(plans.begin(), plans.end(), [&](int a, int b) {
    return tails[a] < tails[b] || (tails[a] == tails[b] && a < b);
  });
  assert(tails[plans[0]] == 8);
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
  auto setup = [&](int id) {
    auto [i, m] = chosen[id];
    int cost = __builtin_popcountll(m);
    prices[id] = cost;
    assert(pc(raw[id]) == 8 + cost);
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
  using I = long long;
  bool alltwo[173] = {};

  vector<Bits> double_possible(raw.size());
  for (int id = 0; id < int(raw.size()); id++) {
    auto [who, m] = chosen[id];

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

  Bits possible = {};
  for (int i = 0; i < n; i++)
    if (alltwo[i])
      put(possible, i);
  auto limit = [&](int id, Bits d, int count) -> int {
    int k = pc(d);
    if (k > 7 || count > 10 || pc(minus(d, quads[id])) > 1 ||
        pc(minus(d, pairs[id])) > 4 ||
        pc(minus(minus(d, pairs[id]), triples[id])) > 3)
      return 0;
    int ar[7], ad[7] = {};
    int size = 0;
    bool edge = false;
    each(d, [&](int i) {
      ar[size] = i;
      for (int j = 0; j < size; j++)
        if (linked(id, i, ar[j])) {
          edge = true;
          ad[size] |= 1 << j;
          ad[j] |= 1 << size;
        }
      size++;
    });
    // If all seven labels are missing, then each of the five
    // extended component symbols supplies a different name. The
    // local ones are connected along updates, the far ones must
    // have a local correction to this same component.
    if (k == 7) {
      bool connected = false;
      for (int i = 0; i < 7; i++) {
        int block = 1 << i;
        for (int j = 0; j < 7; j++) {
          int q = block;
          while (q) {
            block |= ad[__builtin_ctz(q)];
            q &= q - 1;
          }
        }
        connected |= __builtin_popcount(block) >= 5;
      }
      if (!connected)
        return 0;
    }
    // Without a local sum edge each gate can cover at most one
    // unit of effective demand. A credited sum may still supply it.
    if (!edge && count > 6)
      return 0;
    return min(55, min(56 - k, 59 - count));
  };
  struct Record {
    int price, r, limit, size;
    Bits missing;
  };
  long long tested = 0, passed = 0, finals = 0, nums[60][8] = {};
  vector<array<int, 3>> recs;
  for (int id = 0; id < int(raw.size()); id++) {
    setup(id);
    int cost = prices[id];
    if (cost > 19)
      continue;

    // The shorter boundary on the cheaper arm costs at most 27.
    int longest = 27;
    vector<Record> good;
    for (int r : plans) {
      int x = cost + tails[r];
      if (x > longest)
        break;
      Bits d = minus(words[r], raw[id]);
      int k = pc(d);
      if (k > 7)
        continue;
      int b = limit(id, d, k);
      if (!b)
        continue;
      good.push_back({x, r, b, k, d});
      if (x <= 27)
        longest = max(longest, b - x);
    }
    Bits both = combine(possible, double_possible[id]);
    for (int i = 0; i < int(good.size()); i++) {
      auto a = good[i];
      if (a.price * 2 > a.limit)
        continue;
      for (int j = i; j < int(good.size()); j++) {
        auto b = good[j];
        int total = a.price + b.price;
        if (total > a.limit)
          break;
        if (total > b.limit)
          continue;
        tested++;
        int d0 = a.size + b.size - pc(inter(both, inter(a.missing, b.missing)));
        if (total + d0 > 59 || d0 > 10)
          continue;
        passed++;
        auto v = combine(a.missing, b.missing);
        if (limit(id, v, d0) < total)
          continue;
        finals++;
        nums[total][pc(v)]++;
        recs.push_back({id, a.r, b.r});
      }
    }
  }
  cout << raw.size() << " " << tested << " " << passed << " " << finals << endl;
  for (int i = 30; i <= 55; i++) {
    cout << i << " ";
    for (auto a : nums[i])
      cout << a << " ";
    cout << endl;
  }

  struct Slot {
    int x, y, p, id;
  };
  struct Type {
    vector<Slot> gate;
    int length[11];
  };
  using Perm = array<M, 8>;
  Type kind[512];
  Perm afford[56] = {};
  for (int j = 0; j < 512; j++) {
    int t = j / 128, m = j / 2 % 64;
    auto &g = kind[j];
    int ids[11] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10};
    int number = 6;
    for (int price = 0; price <= 55 - number + __builtin_popcount(m); price++)
      afford[price][j / 64] |= M(1) << (j % 64);
    for (int i = 0; i < number; i++) {
      int x[] = {0, 1, 2, 3, (t & 2) ? 2 : 4, (t & 1) ? 3 : 5};
      int y[] = {6, 7, 8, 8, (t & 2) ? 9 : 8, (t & 1) ? 10 : 8};
      int a = x[i], b = y[i];
      if (j % 2)
        swap(a, b);
      int gsize = i < 2 ? 1 : (a == 2 || a == 8 ? 2 : (a == 5 ? 4 : 3));
      g.gate.push_back({a, b, gsize, i});
      if (m >> i & 1) {
        int q = ids[b];
        for (auto &k : ids)
          if (k == q)
            k = ids[a];
      }
    }
    fill(g.length, g.length + 11, 9);
    for (auto &d : g.gate) {
      d.x = ids[d.x];
      d.y = ids[d.y];
      g.length[d.x] = min(g.length[d.x], d.p);
    }
  }
  struct Key {
    int k;
    int ar[7];
    bool rep[7], local[7], global[7];
    int edges[7];
  };
  // A missing name can be the component on EITHER arm. Role b=0
  // matches the local component and corrects the opposite one.
  // Role b=1 uses a local correction. Repeated tags need both signs.
  auto witness = [&](const Key &q, int j) {
    auto &g = kind[j];
    int masks[6] = {}, chosen[11] = {};
    if (q.k + __builtin_popcount(j / 2 % 64) > 7)
      return false;
    int tags[14], size = 0;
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

          for (int l = 3; l < 6; l++) {
            int a = chosen[g.gate[l == 5 ? 3 : 2].x] - 1;
            int v = chosen[g.gate[l].x] - 1;
            if (a >= 0 && v >= 0 && a != v && !(q.edges[a] >> v & 1))
              ok = false;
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

  // A role is one component of one gate capable of supplying a
  // requested name. Group equal component symbols after credit.
  // Reserve every occurrence of a missing name in a single step.
  struct Pattern {
    int used, linked;
  };
  struct Maps {
    vector<Pattern> choices[48];
    int avail;
  };
  vector<Maps> profile(512);
  for (int j = 0; j < 512; j++) {
    auto &g = kind[j];
    auto &m = profile[j];
    int links[11] = {};
    for (int l = 3; l < 6; l++) {
      int a = g.gate[l == 5 ? 3 : 2].x, b = g.gate[l].x;
      links[a] |= 1 << b;
      links[b] |= 1 << a;
    }
    int av = 0;
    for (auto d : g.gate) {
      if (g.length[d.x] >= 2)
        av++;
      if (g.length[d.y] >= 2 && d.x != d.y)
        av++;
    }
    m.avail = av;
    for (int z = 16; z < 48; z++) {
      bool local = z & 2, global = z & 1, rep = z & 4;
      int ar = z >> 3;
      struct Role {
        int id, a, link;
        bool twice;
      };
      vector<Role> roles;
      for (auto d : g.gate) {
        if (g.length[d.x] >= ar && d.p >= ar)
          roles.push_back(
              {d.id, 1 << d.x, links[d.x], global || (d.x == d.y && local)});
        if (d.y != d.x && g.length[d.y] >= ar && d.p + 1 >= ar)
          roles.push_back({d.id, 1 << d.y, links[d.y] | (1 << d.x), local});
      }
      auto &choices = m.choices[z];
      auto add = [&](int a, int l) {
        l &= ~a;
        for (auto q : choices)
          if (q.used == a && (q.linked & l) == q.linked)
            return;
        choices.push_back({a, l});
      };
      for (int k = 0; k < int(roles.size()); k++) {
        auto r = roles[k];
        if (!rep || r.twice)
          add(r.a, r.link);
        if (rep)
          for (int u = 0; u < k; u++) {
            auto s = roles[u];
            if (r.id == s.id && !local && !global)
              continue;
            add(r.a | s.a, r.link | s.link);
          }
      }
      sort(choices.begin(), choices.end(), [](auto p, auto q) {
        return __builtin_popcount(p.used) < __builtin_popcount(q.used);
      });
    }
  }
  auto fast = [&](const Key &q, int j) {
    int extra = 7 - __builtin_popcount(j / 2 % 64) - q.k;
    if (extra < 0)
      return false;
    auto &m = profile[j];
    int ids[7], nn[7], cost = q.k;
    const Pattern *opts[7];
    for (int i = 0; i < q.k; i++) {
      cost += q.rep[i] && !q.local[i] && !q.global[i];
      int z = (q.ar[i] * 2 + q.rep[i]) * 4 + q.local[i] * 2 + q.global[i];
      auto &v = m.choices[z];
      if (v.empty())
        return false;
      opts[i] = v.data();
      nn[i] = v.size();
      if (!extra) {
        int n = 0;
        for (auto p : v) {
          if (p.used & (p.used - 1))
            break;
          n++;
        }
        if (!n)
          return false;
        nn[i] = n;
      }
      int a = i;
      while (a && nn[ids[a - 1]] > nn[i])
        ids[a] = ids[a - 1], --a;
      ids[a] = i;
    }
    if (cost > m.avail)
      return false;
    Pattern sol[7];
    auto step = [&](auto &self, int k, int used, int free) -> bool {
      if (k == q.k)
        return true;
      int i = ids[k];
      int forbid = used, bad = 0;
      for (int z = 0; z < k; z++)
        if (!(q.edges[i] >> ids[z] & 1)) {
          forbid |= sol[z].linked;
          bad |= sol[z].used;
        }
      for (int u = 0; u < nn[i]; u++) {
        auto p = opts[i][u];
        int delta = bool(p.used & (p.used - 1));
        if (delta > free)
          break;
        if ((p.used & forbid) || (p.linked & bad))
          continue;
        sol[k] = p;
        if (self(self, k + 1, used | p.used, free - delta))
          return true;
      }
      return false;
    };
    return step(step, 0, 0, extra);
  };

  unordered_map<M, Perm> cache0;
  auto project = [&](int id, int r, int s) {
    Bits a = minus(words[r], raw[id]), b = minus(words[s], raw[id]),
         d = combine(a, b);
    if (pc(d) > 7)
      return Perm{};
    Key q = {};
    int ids[7];
    // Lossless key. A leading bit then at most seven six-bit fields
    // and the 21 triangular bits of the local signed sum relation.
    M hash = 1;
    each(d, [&](int i) {
      int u = q.k++;
      ids[u] = i;
      q.ar[u] = contains(pairs[id], i)     ? 2
                : contains(triples[id], i) ? 3
                : contains(quads[id], i)   ? 4
                                           : 5;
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
      hash = (hash << u) | (q.edges[u] & ((1 << u) - 1));
    auto it = cache0.find(hash);
    if (it != cache0.end())
      return it->second;
    Perm out = {};
    for (int j = 0; j < 512; j++) {
      bool ok = fast(q, j);
      if (hash % 1231 == 0 || cache0.size() < 10)
        assert(ok == witness(q, j));
      if (ok)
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
  auto solve = [&](int t, M z, int r, int s, int l, int k) {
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

    int type[] = {0, 0, 1, 2, (t & 2) ? 3 : 2, (t & 1) ? 4 : 2};
    int number = 6;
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

        for (M d = absent & ~hit; d; d &= d - 1) {
          int j = __builtin_ctzll(d);
          if ((tag[j] == x && has(V, y - sign[j] * x)) ||
              (tag[j] == abs(y) && has(U, x - sign[j] * y)))
            hit |= M(1) << j;
        }
      }

      auto emit = [&](int g) {
        options[g][credit >= 0].push_back({x, y, hit, credit});
        unionhits[g][credit >= 0] |= hit;
        maxhit[g][credit >= 0] =
            max(maxhit[g][credit >= 0], __builtin_popcountll(hit));
      };
      if (a && b)
        emit(0);

      if (two(l, x) && two(k, y))
        emit(1);
      if (two(k, y))
        emit(2);
      if (two(l, x))
        emit(3);
      emit(4);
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

    Pair val[6] = {};
    // Eliminate impossible signed parents as soon as known.
    // Hidden gate values are relaxed, so a survivor needs replay.
    auto check = [&](int i) {
      Pair a = val[0], b = val[1], s = val[2], d = val[3];
      auto root = [&](I x, I y) { return has(U, x) && has(V, y); };
      auto sum = [&](Pair a, Pair b, Pair c) {
        for (int p : {-1, 1})
          for (int q : {-1, 1})
            if (c.x == p * a.x + q * b.x && c.y == p * a.y + q * b.y)
              return true;
        return false;
      };
      auto partial = [&](Pair a, Pair b) {
        return !a.x || !b.x || root(b.x - a.x, b.y - a.y) ||
               root(b.x + a.x, b.y + a.y);
      };
      if (i == 2)
        return true;
      if (i == 0)
        return partial(a, s);
      if (i == 1)
        return a.x && b.x && s.x ? sum(a, b, s) : partial(b, s);

      // Nearest tree distance by arm, between each pair of
      // visible values. At distance three allow arbitrary values.
      auto distance = [&](I value, int n, int id, Bits labels) {
        if (!n)
          return !value;
        if (n == 1)
          return has(labels, value);
        return n == 3 || two(id, value);
      };
      auto near = [&](int j, int dx, int dy) {
        if (!val[i].x || !val[j].x)
          return true;
        for (int sign : {1, -1})
          if (distance(val[i].x - sign * val[j].x, dx, l, U) &&
              distance(val[i].y - sign * val[j].y, dy, k, V))
            return true;
        return false;
      };
      if (i == 3)
        return near(2, 1, 0);
      if (i == 4)
        return (t & 2) ? near(2, 0, 1) && near(3, 1, 1)
                       : near(2, 1, 0) && near(3, 2, 0);
      int x = !(t & 1), y = t & 1;
      return near(3, x, y) && near(2, x + 1, y) &&
             near(4, x + 1 + !(t & 2), y + bool(t & 2));
    };

    int triple = -1, hasDX = -1, hasDY = -1;
    auto allowed = [&](int mask) {
      // A repeated component among credited gates can supply at most
      // two distinct requests. On adjacent updates their difference
      // is a single signed live raw double.
      int common[] = {60, 28, 44, 0};
      if (__builtin_popcount(mask & common[t]) > 2)
        return false;
      auto paired = [&](bool y) {
        int &result = y ? hasDY : hasDX;
        if (result < 0) {
          result = 0;
          for (int i : labels[r])
            if (contains(words[s], i) && has(y ? V : U, 2 * names[i]))
              result = 1;
        }
        return bool(result);
      };
      if ((mask & 12) == 12 && !paired(false))
        return false;
      if ((mask & 20) == 20 && !paired(t & 2))
        return false;
      if ((mask & 40) == 40 && !paired(t & 1))
        return false;
      // Three credited roots A, B and S must have one request sign
      // throughout and a local additive relation among those names.
      if ((mask & 7) != 7)
        return true;
      if (triple < 0) {
        triple = 0;
        for (int w : {r, s}) {
          for (int i : labels[w])
            if (contains(U, i) && contains(V, i))
              for (int j : labels[w])
                if (i < j && contains(U, j) && contains(V, j))
                  for (int x : rel[i][j])
                    if (x >= 0 && x != i && x != j && contains(words[w], x))
                      triple = 1;
        }
      }
      return bool(triple);
    };

    while (z) {
      int mask = __builtin_ctzll(z);
      z &= z - 1;
      int order[] = {2, 3, 4, 5, 0, 1};
      M rem[7] = {};
      int maxreq[7] = {};
      for (int h = number - 1; h >= 0; h--) {
        int i = order[h];
        maxreq[h] = maxreq[h + 1] + maxhit[type[i]][mask >> i & 1];
        rem[h] = rem[h + 1] | unionhits[type[i]][mask >> i & 1];
      }
      if (absent & ~rem[0])
        continue;
      test[t][3]++;
      if (!allowed(mask))
        continue;
      auto search = [&](auto &self, int h, M need, M used) -> bool {
        if ((need & ~rem[h]) || __builtin_popcountll(need) > maxreq[h])
          return false;
        if (h == number)
          return true;
        int i = order[h], c = mask >> i & 1;
        if (!c) {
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
  auto bit_and = [](Perm x, Perm y) {
    for (int i = 0; i < 8; i++)
      x[i] &= y[i];
    return x;
  };
  auto rev = [](Perm x) {
    for (auto &a : x)
      a = ((a & 0x5555555555555555ULL) << 1) |
          ((a & 0xaaaaaaaaaaaaaaaaULL) >> 1);
    return x;
  };
  unordered_map<M, vector<Hit>> reduced0;
  long long q1 = 0, q2 = 0, q3 = 0, q4 = 0, q5 = 0, topology[4] = {};
  for (auto [id, r, s] : recs) {
    auto a = bit_and(project(id, r, s),
                     afford[2 * prices[id] + tails[r] + tails[s]]);
    if (a == Perm{})
      continue;
    reduced0[(M(r) << 32) | s].push_back({id, a});
    q1++;
  }

  vector<vector<int>> rings(40);
  for (int id = 0; id < int(raw.size()); id++)
    rings[prices[id]].push_back(id);

  const bool report = std::getenv("WALSH_PROGRESS") != nullptr;
  if (report)
    cerr << q1 << " " << reduced0.size() << " " << cache0.size() << endl;
  int ct = 0;
  for (auto &[key, active] : reduced0) {

    if (report && ct++ % 50 == 0)
      cerr << ct << " " << q4 << " " << q5 << " " << test[0][3] << " "
           << test[1][3] << " " << test[2][3] << " " << test[3][3] << endl;
    int r = key >> 32, s = (int)key, c = tails[r] + tails[s], low = 55;
    Perm allowed = {};
    for (auto &u : active) {
      low = min(low, prices[u.id]);
      for (int z = 0; z < 8; z++)
        allowed[z] |= u.ok[z];
    }
    Bits pool = combine(words[r], words[s]), shared = inter(words[r], words[s]);
    for (int price = low; price + c + low <= 55; price++) {
      auto m = bit_and(allowed, afford[price + c + low]);
      if (m == Perm{})
        break;
      for (int v : rings[price]) {
        q2++;
        Bits d = minus(pool, raw[v]);
        int k = pc(d);
        if (k > 7 || price + c + low + k > 56)
          continue;
        int count = k + pc(minus(inter(d, shared),
                                 combine(possible, double_possible[v])));
        if (limit(v, d, count) < price + c + low)
          continue;
        auto mask = bit_and(m, rev(project(v, r, s)));
        if (mask == Perm{})
          continue;
        q3++;
        for (auto &u : active) {
          int z0 = c + price + prices[u.id];
          if (prices[u.id] > price || z0 > 55)
            continue;
          auto ok = bit_and(bit_and(mask, u.ok), afford[z0]);
          if (ok == Perm{})
            continue;
          q4++;
          for (int t = 0; t < 4; t++) {
            for (int side = 0; side < 2; side++) {
              M z = 0;
              for (int i = 0; i < 64; i++)
                if (ok[2 * t + i / 32] >> (2 * (i % 32) + side) & 1)
                  z |= M(1) << i;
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
  }
  cout << q1 << " " << reduced0.size() << " " << q2 << " " << q3 << " " << q4
       << " " << q5 << " " << cache0.size() << endl;
  for (int t = 0; t < 4; t++)
    cout << t << " " << topology[t] << " " << test[t][3] << " " << test[t][4]
         << endl;

  for (int i = 0; i < 4; i++) {
    int t, mask, u;
    cin >> t >> mask >> u;
    int req[2];
    for (int &r : req) {
      int m;
      cin >> m;
      vector<int> v(m);
      for (auto &k : v)
        cin >> k;
      r = find(labels.begin(), labels.end(), v) - labels.begin();
      assert(r < int(labels.size()));
    }
    int l = rawid[u].at(i != 0), k = rawid[u].at(i != 2);
    int r = req[0], s = req[1];
    for (int x : {0, 1}) {
      int j = 128 * t + 2 * mask + x;
      assert((project(x ? k : l, r, s)[j / 64] >> (j % 64)) & 1);
    }
    auto old = test[t][4];
    solve(t, M(1) << mask, r, s, l, k);
    assert(test[t][4] == old + 1);
    cout << t << " " << mask << " " << prices[l] + prices[k] << " " << tails[r]
         << " " << tails[s] << endl;
  }
}
