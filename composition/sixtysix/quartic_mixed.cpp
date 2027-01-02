// LXVI. Mixed detector bounds using the historical linear elimination.
#define main archived_main
#include "../sixtythree/quartic.cpp"
#undef main

struct Extra : Exact {
  // Same conservative pivot elimination after an arbitrary sparse input.
  void insert_extra() {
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
};

map<W, int> column;
vector<Graph> nc(int t) {
  if (!t)
    return {Graph{}};
  int a = countr_zero(unsigned(t));
  vector<Graph> result;
  for (int u = t ^ (1 << a), k = 0; u; u &= u - 1, k++) {
    if (k % 2)
      continue;
    int b = countr_zero(unsigned(u));
    int inner = t & ((1 << b) - 1) & ~(1 << a),
        outer = t & ~(inner | (1 << a) | (1 << b));
    for (auto p : nc(inner))
      for (auto q : nc(outer)) {
        auto z = p;
        z.insert(z.end(), q.begin(), q.end());
        z.emplace_back(a, b);
        result.push_back(z);
      }
  }
  return result;
}
void star() {
  for (int i = 0; i < n; ++i)
    column[words[i]] = i;
  for (int extra : {3, 5}) {
    Extra s;
    for (int j = 1; j <= 7; ++j)
      for (auto hit : TR[{0, j}])
        s.add(hit, 1);
    for (auto hit : TR[{0, 1}])
      s.add(hit, extra);
    auto cnt = s.inserted.size();
    int older = s.ignored;
    for (int u = 0; u < 16384; u++) {
      W phases = {};
      int mask = 0;
      for (int i = 1; i <= 7; ++i) {
        phases[i] = u >> (2 * i - 2) & 3;
        if (phases[i] & 1)
          mask |= 1 << i;
      }
      if (!is_sorted(phases.begin() + 2, phases.end()) ||
          popcount(unsigned(mask)) != 4)
        continue;
      int size = 0;
      for (unsigned t = 0; t < 256; t++)
        if (2 * popcount(t & mask) == popcount(t)) {
          for (auto matching : nc(t)) {
            for (int v = 0; v < (1 << matching.size()); ++v) {
              W word = {};
              int value = 0;
              for (int k = 0; k < int(matching.size()); ++k) {
                auto [a, b] = matching[k];
                if (v >> k & 1) {
                  swap(a, b);
                  value += 4;
                }
                word[a] = 1;
                word[b] = -1;
                value += 2 * phases[a];
              }
              s.put(column.at(word), root[value % 8]);
            }
            ++size;
            s.insert_extra();
          }
        }
      assert(size == 183);
      static bool first = true;
      if (!first)
        cout << ",";
      first = false;
      cout << "[" << extra << "," << u << "," << s.deficiency() << ","
           << s.ignored << "]" << endl;
      s.rewind(cnt, older);
    }
  }
}
struct ActiveQuad {
  Mask visible;
  array<int, n> flip;
  int cap;
};
vector<ActiveQuad> quads;
vector<array<int, 256>> cuts;

void prepare_all() {
  prepare();
  for (int i = 0; i < n; ++i)
    column[words[i]] = i;
  for (int i = 0; i <= 8; i++)
    for (int j = -8; j <= 8; j++)
      coeff[i][j + 8] = central(i, j);
  // Active upper bounds at sizes 3...8, including non-full at eight.
  int costs[9] = {0, 0, 0, 102, 133, 63, 99, 51, 127};
  int cat[] = {1, 1, 2, 5, 14};
  for (unsigned a = 0; a < 256; ++a) {
    if (popcount(a) < 3)
      continue;
    if (popcount(a) == 4 && a < 128) {
      array<int, 256> cut = {};
      for (unsigned t = 1; t < 256; ++t)
        if (2 * popcount(a & t) == popcount(t))
          cut[t] = cat[popcount(t) / 2];
      cuts.push_back(cut);
    }
    ActiveQuad q{};
    q.cap = costs[popcount(a)];
    for (int j = 0; j < n; ++j) {
      W w = words[j];
      int sum = 0;
      for (int k = 0; k < 8; ++k)
        if (a >> k & 1)
          sum += w[k], w[k] *= -1;
      if (!sum)
        q.visible[j] = true, q.flip[j] = column.at(w);
    }
    quads.push_back(q);
  }
}
bool possible(Mask miss, int qty, int budget) {
  if (budget > 51 * qty + 183)
    return false;
  if (miss.none())
    return true;
  if (qty) {
    for (auto &t : tests)
      if (possible(miss & ~t.visible, qty - 1, budget - t.cap))
        return true;
    return false;
  }
  for (auto &q : quads)
    if (q.cap >= budget && (miss & ~q.visible).none()) {
      bool ok = true;
      for (int i = 0; i < n && ok; ++i)
        if (miss[i] && q.flip[i] != i && miss[q.flip[i]])
          ok = false;
      if (ok)
        return true;
    }
  return false;
}
bool full_only(Mask miss, int count) {
  int size[256] = {};
  for (int i = 0; i < n; ++i)
    if (miss[i]) {
      int t = 0;
      for (int k = 0; k < 8; ++k)
        if (words[i][k])
          t |= 1 << k;
      ++size[t];
    }
  vector<int> sectors;
  for (int t = 1; t < 256; ++t)
    if (size[t])
      sectors.push_back(t);
  for (int i = 0; i < 35; ++i)
    for (int j = 0; j <= i; ++j)
      for (int k = 0; k <= (count == 2 ? 0 : j); ++k) {
        bool ok = true;
        for (int t : sectors) {
          int a = cuts[i][t], b = cuts[j][t], c = count == 2 ? 0 : cuts[k][t];
          if ((!!a + !!b + !!c) < 2 || a + b + c < size[t]) {
            ok = false;
            break;
          }
        }
        if (ok)
          return true;
      }
  return false;
}
void run_mixed() {
  set<Graph> gs = {Graph{}};
  bool first = true;
  for (int m = 1; m <= 8; m++) {
    set<Graph> ne;
    for (auto g : gs)
      for (auto e : edges) {
        if (count(g.begin(), g.end(), e) == 3)
          continue;
        g.push_back(e);
        ne.insert(relabel(g));
        g.pop_back();
      }
    gs = move(ne);
    if (m < 4)
      continue;
    for (int q = 1; 2 * q + m <= 10; q++) {
      int qty = 10 - 2 * q - m;
      int c[6] = {};
      int cap = 51 * qty + 183 * q;
      if (1107 - 141 * m > cap)
        continue;
      if (!first)
        cout << ",";
      first = false;
      cout << "{\"cones\":" << m << ",\"quadrics\":" << q
           << ",\"candidates\":[";
      bool start = true;
      for (auto g : gs) {
        Mask miss = missing(g);
        int need = 1107 - 141 * m + (loss(g) + DEN - 1) / DEN;
        if (need > cap)
          continue;
        c[0]++;
        if (q == 1 && !possible(miss, qty, need))
          continue;
        c[1]++;
        need = max(need, hall(g));
        if (need > cap)
          continue;
        need = max(need, separated(g));
        if (need > cap)
          continue;
        c[2]++;
        if (q == 1 && !possible(miss, qty, need))
          continue;
        PhaseCases v;
        v.run(g);
        c[3] += v.representatives;
        need = max(need, v.smallest);
        if (need > cap)
          continue;
        c[4]++;
        if (q == 1 && !possible(miss, qty, need))
          continue;
        if (q > 1 && need > cap - 50 && !qty && !full_only(miss, q))
          continue;
        c[5]++;
        if (!start)
          cout << ",";
        start = false;
        cout << "[\"" << label(g) << "\"," << need << "," << miss.count()
             << "]";
      }
      cout << "],\"stages\":[" << gs.size();
      for (int i : c)
        cout << "," << i;
      cout << "]}" << endl;
    }
  }
}
int main() {
  prepare_all();
  cout << "{\"mixed\":[";
  run_mixed();
  cout << "],\"double_star\":[";
  star();
  cout << "]}" << endl;
}
