// Exhaust all forty-five interleavings through a common depth bound.
// The fixed reads are free. Charge one for each join or payment.
#include "loans.hpp"
#include <cstring>
#include <memory>
#include <stdexcept>
using namespace loans;
namespace {
const int initial = 55;
int phase(int p, int j, int choice = 0) { return p * 18 + 2 * j + choice; }
struct Next {
  Move w{};
  int p = -1, j = -1;
  bool end = false;
  vector<pair<int, int>> D;
};
Next nexts[57];
void setupN() {
  for (int p = 0; p <= 2; p++)
    for (int j = 0; j <= 8; j++)
      for (int i = 0; i < 2; i++) {
        auto &z = nexts[phase(p, j, i)];
        if (j == 8 && p == 2) {
          z.end = true;
          continue;
        }
        if ((i == 0 && p >= 2) || (i == 1 && j >= 8))
          continue;
        z.p = p + (i == 0);
        z.j = j + (i == 1);
        z.w = i == 0 ? seq[6 + p] : seq[8 + j];
      }
  auto &I = nexts[initial];
  I.w = seq[5];
  I.p = 0;
  I.j = 0;
  for (int k = 0; k <= initial; k++) {
    auto &z = nexts[k];
    if (z.p < 0)
      continue;
    map<int, int> D;
    auto act = [&](Move t) {
      D[t.a]++;
      D[t.b] += (t.n == 2 ? 1 : -1);
      D[t.c]--;
    };
    act(z.w);
    for (int i = z.p; i < 2; i++)
      act(seq[6 + i]);
    for (int i = z.j; i < 8; i++)
      act(seq[8 + i]);
    for (auto e : D)
      if (e.second > 0)
        z.D.push_back(e);
  }
}
// Intern exact keys. The membership mask names actual stock entries,
// never hash fingerprints. The decoder recovers both sorted lists.
using U = uint32_t;
using L = uint64_t;
struct Store {
  static constexpr int shift = 20, slots = 1 << shift, mask = slots - 1;
  vector<unique_ptr<U[]>> pages;
  unique_ptr<U[]> head;
  U last = 0;
  int bits;
  U member[1 << 22] = {};
  Id elem[32];
  int used = 0;
  void prepare(int b) {
    bits = b;
    head = make_unique<U[]>(1u << bits);
    auto track = [&](Id x) {
      if (used < 32 && !member[x]) {
        elem[used] = x;
        member[x] = 1u << used++;
      }
    };
    for (int j = 0; j < first.n; j++)
      track(first.v[j]);
    for (int j = 5; j < 16; j++)
      for (int x : {seq[j].a, seq[j].b, seq[j].c})
        track(x);
  }
  U *at(U key) { return pages[key >> shift].get() + (key & mask); }
  U insert(const State &s) {
    U key[37], m = 0;
    key[0] = s.k + (s.n << 6) + (s.m << 12);
    int i = 2;
    for (int j = 0; j < s.n; j++) {
      U b = member[s.v[j]];
      if (b)
        m |= b;
      else
        key[i++] = s.v[j];
    }
    key[1] = m;
    for (int j = s.n; j < s.n + s.m; j++)
      key[i++] = s.v[j];
    L h = 0;
    for (int j = 0; j < i; j++)
      h = (h ^ (key[j] + 1)) * 0x9e3779b97f4a7c15ull;
    U &bin = head[h >> (64 - bits)];
    for (U p = bin; p; p = *at(p)) {
      if (at(p)[1] == key[0] && at(p)[2] == key[1] &&
          !memcmp(key + 2, at(p) + 3, sizeof(U) * (i - 2)))
        return 0;
    }
    if (!last || int(last & mask) + i + 1 >= slots) {
      if (pages.size() >= (1u << (32 - shift)))
        throw length_error("key store");
      last = U(pages.size()) << shift;
      pages.push_back(make_unique_for_overwrite<U[]>(slots));
      if (!last)
        last++;
    }
    U *q = at(last);
    *q = bin;
    memcpy(q + 1, key, sizeof(U) * i);
    bin = last;
    last += i + 1;
    return bin;
  }
  State state(U p) {
    auto q = at(p) + 1;
    State s;
    s.k = q[0] & 63;
    s.n = (q[0] >> 6) & 63;
    s.m = q[0] >> 12;
    U m = q[1];
    q += 2;
    int j = 0;
    while (m) {
      s.v[j++] = elem[__builtin_ctz(m)];
      m &= m - 1;
    }
    while (j < s.n + s.m)
      s.v[j++] = *q++;
    sort(s.v, s.v + s.n);
    return s;
  }
} seen;
vector<U> frontier[100];
bool inert[1 << 22] = {};
bool single(int t) { return __builtin_popcount(column(t)) <= 4; }

// With no open debts, fit reduces to matching on at most five labels.
// Cache those answers for all demand subsets and mark which of these
// labels can be delivered by every possible new debt. The full multiset
// recursion remains the fallback once debts overlap.
int flag[1 << 22] = {}, pay[1 << 22] = {}, few[1 << 12] = {};
int demand[57] = {};
void initfit() {
  int n = 0, V[12];
  for (int j = 0; j <= initial; j++)
    for (auto [x, v] : nexts[j].D) {
      assert(v == 1);
      if (!flag[x]) {
        assert(n < 12);
        V[n] = x;
        flag[x] = 1 << n++;
        for (int a = 0; a < 3; a++)
          for (int k = 0; k < 162; k++) {
            int z = repl(x, a, k);
            if (join(z, x ^ neg) >= 0)
              pay[z] |= flag[x];
          }
      }
      demand[j] |= flag[x];
    }
  for (int m = 1; m < (1 << n); m++) {
    int p = __builtin_ctz(m), r = m & (m - 1);
    few[m] = 1 + few[r];
    for (int u = r; u; u &= u - 1) {
      int t = __builtin_ctz(u);
      if (join(V[p], V[t]) >= 0)
        few[m] = min(few[m], 1 + few[r ^ (1 << t)]);
    }
  }
}
int available(const State &s) {
  int R = 0;
  for (int j = 0; j < s.n; j++)
    R |= flag[s.v[j]];
  return R;
}

int bound;
long edges = 0, repays = 0, skipfit = 0, automated = 0, m0 = 0, kept = 0;
long counts[57] = {};
bool enough(const State &s, int rem) {
  auto &D = nexts[s.k].D;
  if (rem >= (int)D.size() + s.m)
    return true;
  int R[70], debt[34];
  int l = 0;
  copy(s.v + s.n, s.v + s.n + s.m, debt);
  for (auto [x, v] : D) {
    int need = v - s.has(x) + count(debt, debt + s.m, x);
    for (int j = 0; j < need; j++)
      R[l++] = x;
  }
  return fit(R, l, debt, s.m, rem);
}
void step(State &, int, bool, int = -1);
void moves(const State &s, int d, int live = -1) {
  auto &q = nexts[s.k];
  Move w = q.w;
  int rem = (bound - d - s.m) / 2;
  if (live < 0)
    live = s.m <= 1 ? available(s) : 0;
  if (!q.end && d + s.m < bound && s.missing(w)) {
    int A[34], l = 0, B[34], r = 0;
    for (int i = 0; i < s.n; i++) {
      int x = s.v[i];
      if (protect[x] || s.owes(x) || x == w.a || (w.n == 2 && x == w.b))
        continue;
      if (inert[x])
        B[r++] = x;
      else
        A[l++] = x;
    }
    for (int z = 0; z < l; z++) {
      int x = A[z], q = single(x) ? r : 0;
      for (int j = -q; j < z; j++) {
        int y = j < 0 ? B[~j] : A[j], m = join(x, y);
        if (m < 0 || s.blocked(m, x, y))
          continue;
        edges++;
        bool tested = false;
        if (!s.m) {
          // The next loan both produces m and incurs a debt on m.
          // These cancel in the terminal count for that label.
          int unsatisfied = demand[s.k] & (~live | flag[x] | flag[y]);
          int cost = few[unsatisfied];
          if (cost > rem || (cost == rem && !(pay[m] & unsatisfied))) {
            skipfit++;
            continue;
          }
          tested = cost < rem;
        }
        State t = s;
        t.act({2, x, y, m});
        t.open(m);
        step(t, d + 1, tested);
      }
    }
  }
  if (!s.m)
    return;
  for (int j = s.n; j < s.n + s.m; j++) {
    int x = s.v[j];
    if ((j != s.n && x == s.v[j - 1]) || !s.has(x))
      continue;
    for (int k = 0; k < 3; k++)
      for (auto [a, b] : spl[fac(x, k)]) {
        int h = repl(x, k, a), l = repl(x, k, b);
        if (protect[h] || protect[l] || column(h) == column(l) ||
            s.blocked(h, x) || s.blocked(l, x))
          continue;
        repays++;
        int ready = -1;
        if (s.m == 1) {
          ready = (live & ~flag[x]) | flag[h] | flag[l];
          if (few[demand[s.k] & ~ready] > rem) {
            skipfit++;
            continue;
          }
        }
        State t = s;
        t.close(x);
        t.act({1, x, h, l});
        step(t, d + 1, s.m == 1, ready);
      }
  }
}
void step(State &s, int d, bool tested, int ready) {
  assert(bound >= d + s.m);
  auto &q = nexts[s.k];
  int rem = (bound - d - s.m) / 2;
  if (!tested && !enough(s, rem)) {
    skipfit++;
    return;
  }
  if (q.end) {
    if (!s.m) {
      throw logic_error("a cheaper schedule exists");
    }
  } else {
    Move t = q.w;
    if (!s.missing(t)) {
      if (s.blocked(t.c, t.a, t.n == 2 ? t.b : -1) ||
          (t.n == 1 && s.blocked(t.b, t.a))) {
        if (!s.m)
          return;
      } else {
        s.act(t);
        automated++;
        if (q.p < 2) {
          State u = s;
          u.k = phase(q.p, q.j, 0);
          step(u, d, true);
        }
        if (q.j < 8 || q.p == 2) {
          s.k = phase(q.p, q.j, 1);
          step(s, d, true);
        }
        return;
      }
    } else if (!s.m && rem == 0)
      return;
  }
  if (!s.m) {
    m0++;
    moves(s, d, ready);
    return;
  }
  auto index = seen.insert(s);
  if (index) {
    counts[s.k]++;
    frontier[d].push_back(index);
    kept++;
  }
}
} // namespace
int main() {
  setup();
  setupN();
  initfit();
  for (auto x : col)
    assert(1 <= __builtin_popcount(x) && __builtin_popcount(x) <= 2);
  cin >> bound;
  assert(36 <= bound && bound <= 46 && bound % 2 == 0);
  seen.prepare(bound > 44 ? 26 : bound > 42 ? 23 : 20);
  for (int j = 0; j < first.n; j++) {
    int x = first.v[j];
    if (protect[x] || __builtin_popcount(column(x)) != 3)
      continue;
    for (int k = 0; k < j; k++)
      if (inert[first.v[k]])
        assert(join(first.v[k], x) < 0);
    inert[x] = true;
  }
  int d, n;
  vector<State> roots[100];
  int roots_count = 0;
  while (cin >> d >> n) {
    roots_count++;
    assert(d >= 21 && d <= 35 && 0 <= n && n <= 1 && (d + n) % 2 == 0);
    State s;
    s.n = 28 - n;
    s.m = n;
    s.k = initial;
    for (int i = 0; i < 28; i++)
      cin >> s.v[i];
    roots[d].push_back(s);
  }
  assert(roots_count == 103);
  for (int z = 21; z <= bound; z++) {
    for (auto &t : roots[z])
      step(t, z, false);
    cout << "d " << z << " in " << frontier[z].size() << " known " << kept
         << " visits " << edges << " " << repays << " m0 " << m0 << " skip "
         << skipfit << " auto " << automated << "\n"
         << flush;
    for (auto t : frontier[z])
      moves(seen.state(t), z);
    vector<U>().swap(frontier[z]);
  }
  cout << "DONE " << kept << " ";
  for (int i = 0; i < 57; i++)
    if (counts[i])
      cout << i << "=" << counts[i] << " ";
  cout << "\n";
}
