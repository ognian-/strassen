// Signed before-and-after charts, all original pivot support choices.
// t=0 through 2 are the parity planes before shifting.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main previous_main
#include "../twentythree/rdic.cpp"
#undef main
#pragma GCC diagnostic pop
namespace {
Rows input_rows() {
  int n;
  cin >> n;
  Rows v(n);
  for (auto &x : v)
    cin >> x.a >> x.b >> x.c;
  return v;
}
int lead(U m) { return 63 - __builtin_clzll(m); }
int pop(U m) { return __builtin_popcountll(m); }
struct Binary {
  U a[44] = {};
  int size = 0;
  U reduce(U x) const {
    U free = 0;
    while (x) {
      int i = lead(x);
      if (!a[i]) {
        free |= U(1) << i;
        x ^= U(1) << i;
      } else
        x ^= a[i];
    }
    return free;
  }
  void add(U x) {
    while (x) {
      int i = lead(x);
      if (!a[i]) {
        a[i] = x;
        size++;
        return;
      }
      x ^= a[i];
    }
  }
};
struct Stored {
  int k = 0;
  Row value[44];
  int d[44], id[44] = {};
  Stored(Rows rows) {
    for (int t = 0; t < 3; t++) {
      int j = 0;
      for (auto x : rows) {
        while (x.a) {
          int i = lead(x.a);
          if (!id[i]) {
            value[k] = x;
            d[k] = t;
            id[i] = ++k;
            break;
          }
          x.sub(value[id[i] - 1]);
        }
        if (!x.a && (x.b || x.c))
          rows[j++] = {x.b, x.c, 0};
      }
      rows.resize(j);
    }
  }
};
struct Chart {
  int n, offsets[44], from[44];
  U h, q[2];
  U binary(U m) const {
    // Discard the root of each rebased difference.
    U result = 0;
    for (int i = 0; i < n; i++)
      result |= ((m >> from[i] ^ m >> offsets[i]) & 1) << i;
    return result;
  }
  Rows project(const Rows &v) const {
    Rows result;
    for (auto x : v) {
      Row y{}, z{};
      for (int i = 0; i < n; i++) {
        y.a |= (x.a >> from[i] & 1) << i;
        y.b |= (x.b >> from[i] & 1) << i;
        y.c |= (x.c >> from[i] & 1) << i;
        z.a |= (x.a >> offsets[i] & 1) << i;
        z.b |= (x.b >> offsets[i] & 1) << i;
        z.c |= (x.c >> offsets[i] & 1) << i;
      }
      y.sub(z);
      result.push_back(y);
    }
    return result;
  }
  void read() {
    cin >> n >> h >> q[0] >> q[1];
    for (int i = 0; i < n; i++)
      cin >> from[i] >> offsets[i];
    assert(!binary(q[0]) && !binary(q[1]));
  }
};
vector<U> minimal(vector<U> a) {
  sort(a.begin(), a.end(),
       [](U x, U y) { return pop(x) == pop(y) ? x < y : pop(x) < pop(y); });
  vector<U> b;
  for (auto x : a)
    if (none_of(b.begin(), b.end(), [&](U y) { return (x & y) == y; }))
      b.push_back(x);
  assert(!b.empty());
  return b;
}
struct Reading {
  int arrival, prediction;
  long long gap;
  vector<U> best;
};
Reading repair(const Stored &s, const Chart &c, const Flag &f,
               Binary separate) {
  Binary bare{}, want{};
  int hit = 4, guess = 4, current = 0, raw = 0;
  vector<U> best = {0};
  for (int t = 0; t < 3; t++) {
    while (current < f.ranks[t])
      want.add(f.basis[current++]);
    while (raw < s.k && s.d[raw] <= t)
      bare.add(c.binary(s.value[raw++].a));
    if (hit == 4 && !want.reduce(c.h))
      hit = t + 1;
    if (guess == 4 && !bare.reduce(c.h))
      guess = t + 1;
    int extra = want.size - bare.size;
    if (!extra)
      continue;
    assert(t > 0 && extra > 0 && extra <= 2);
    vector<pair<U, U>> candidates;
    for (int a = 0; a < (1 << t); a++)
      for (int b = 0; b < (c.q[1] ? (1 << t) : 1); b++) {
        if (!a && !b)
          continue;
        // A negative kernel representative gives the same residual
        // modulo the free flag, and the same pivot support.
        Row x{};
        for (int i = 0; i < a; i++)
          x.sub({c.q[0], 0, 0});
        for (int i = 0; i < b; i++)
          x.sub({c.q[1], 0, 0});
        U mask = 0;
        bool ok = true;
        for (int d = 0; d < t; d++) {
          while (x.a) {
            int i = s.id[lead(x.a)] - 1;
            if (i < 0 || s.d[i] > d) {
              ok = false;
              break;
            }
            x.sub(s.value[i]);
            mask |= U(1) << i;
          }
          if (!ok)
            break;
          x = {x.b, x.c, 0};
        }
        if (!ok)
          continue;
        U z = bare.reduce(c.binary(x.a));
        if (!z)
          continue;
        assert(!want.reduce(z));
        candidates.emplace_back(z, mask);
      }
    vector<U> joint;
    for (U p : best)
      for (auto [x, m] : candidates) {
        if (extra == 1)
          joint.push_back(m | p);
        else
          for (auto [y, v] : candidates)
            if (x < y)
              joint.push_back(v | m | p);
      }
    best = minimal(move(joint));
  }
  int cost = pop(best.front());
  while (pop(best.back()) > cost)
    best.pop_back();
  assert(separate.size <= want.size);
  return {hit, guess,
          (1LL << (c.n - separate.size)) - (1LL << (c.n - want.size)), best};
}
} // namespace
int main() {
  int l, m, k;
  cin >> l >> m >> k;
  Rows base = input_rows();
  vector<Rows> stack(m);
  for (auto &q : stack)
    q = input_rows();
  vector<vector<int>> keys(k);
  vector<Stored> cache;
  for (auto &word : keys) {
    int r;
    cin >> r;
    word.resize(r);
    Rows raw = base;
    for (int &i : word) {
      cin >> i;
      raw.insert(raw.end(), stack[i].begin(), stack[i].end());
    }
    cache.emplace_back(raw);
  }
  for (int z = 0; z < l; z++) {
    Chart c;
    c.read();
    Rows before = c.project(base);
    vector<Rows> projected(m);
    vector<Flag> single(m);
    auto mandatory = lifted(before);
    for (int b = 0; b < m; b++) {
      projected[b] = c.project(stack[b]);
      Rows v = before;
      v.insert(v.end(), projected[b].begin(), projected[b].end());
      single[b] = lifted(v);
    }
    for (int i = 0; i < k; i++) {
      Binary separate{};
      Rows w = before;
      if (keys[i].empty())
        for (U x : mandatory.basis)
          separate.add(x);
      for (int b : keys[i]) {
        w.insert(w.end(), projected[b].begin(), projected[b].end());
        for (U x : single[b].basis)
          separate.add(x);
      }
      auto r = repair(cache[i], c, lifted(w), separate);
      cout << r.arrival << " " << r.prediction << " " << r.gap;
      for (U x : r.best)
        cout << " " << x;
      cout << "\n";
    }
  }
}
