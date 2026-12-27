// Adapted from LIV changes.cpp. Save the pre-reset compulsory receipt
// separately. The last question may use a signed set difference. Prices
// retain one extra axis for the charge per lookup.
#include "thermal.hpp"

namespace {
struct Term {
  int b = 0, r = 0, w = 0, p = 0, lookup = 0;
  bool le(const Term &s) const {
    return b <= s.b && r <= s.r && w <= s.w && p <= s.p && lookup <= s.lookup;
  }
  void add(Term a) {
    b += a.b;
    r += a.r;
    w += a.w;
    p += a.p;
    lookup += a.lookup;
  }
};
struct Plan {
  int marks = 0, edits = 0, scope = 0;
  vector<Term> fees;
  vector<short> word;
  bool dominates(const Plan &other) const {
    if (marks > other.marks || edits > other.edits || (scope & ~other.scope))
      return false;
    for (auto &t : fees) {
      bool found = false;
      for (auto &u : other.fees)
        if (t.le(u)) {
          found = true;
          break;
        }
      if (!found)
        return false;
    }
    return true;
  }
  void merge(Term u) {
    for (auto &v : fees)
      if (u.le(v))
        return;
    erase_if(fees, [&](Term v) { return v.le(u); });
    fees.push_back(u);
  }
  void branch(const Plan &other) {
    marks += other.marks;
    edits += other.edits;
    scope |= other.scope;
    for (auto u : other.fees)
      merge(u);
    word.insert(word.end(), other.word.begin(), other.word.end());
  }
};
using Price = vector<Plan>;

struct Surface {
  Game g;
  unordered_map<Key, Price, Hash> memo;
  Price done{{0, 0, 0, {{}}, {0}}}, none;
  Price revealed{{0, 0, 0, {{}}, {-2, 0, 0}}};
  array<long long, 12> stats{};
  void store(Price &W, Plan q) {
    if (q.marks > 6)
      return;
    for (auto &v : W)
      if (v.dominates(q))
        return;
    erase_if(W, [&](const Plan &v) { return q.dominates(v); });
    W.push_back(move(q));
    stats[0] = max<long long>(stats[0], W.size());
  }
  static int license(Term a, int stage) {
    int mask = (a.r != 0) + 2 * (a.w != 0) + 4 * (a.p != 0);
    return mask;
  }
  static int need(int digit, int x) {
    return bool(digit & x) + 2 * bool((digit >> 1) & x);
  }
  // token has only the old compulsory receipt (if still live), the
  // index of its read and an indicator for the first reset having run.
  static constexpr int RESET = 4096, LOW = 1023;
  static int recode(int y, int ordinal) { return y | (ordinal << 10); }
  void last(Node h, Price &best, int token) {
    auto &S = g.last(h.S, h.stage);
    if (S.floor > h.cap)
      return;
    auto &machine = g.G[h.stage];
    int live = token ? g.livebits(h.S, h.stage) : 0;
    for (int j : S.masks) {
      auto &query = machine.queries[j];
      if (!token && query.n > h.cap)
        break;
      int x = query.mask, u = need(machine.digit, x);
      int marks = (h.used & x) ? popcount(unsigned(u & h.warm & ~h.cert)) : 0;
      int base = bool(u) + popcount(unsigned(u & ~h.warm)) + marks;
      if (base >= h.cap)
        continue;
      int waiver = h.due == 1 && !(u & 2);
      auto submit = [&](int size, int ord) {
        int bill = base + size;
        if (bill > h.cap)
          return;
        Term a{bill, 0, waiver, 0, ord > 0};
        int f = license(a, h.stage) | (ord > 0 ? 8 : 0) |
                (ord > 0 && ord < 3 ? 16 : 0);
        if (any_of(best.begin(), best.end(), [&](const Plan &v) {
              return v.marks <= marks && !(v.scope & ~f) && v.fees[0].le(a);
            }))
          return;
        Plan P{marks, waiver, f, {a}, {short((ord << 12) + 4 * x + u)}};
        int sides = 0;
        for (auto &r : query.groups)
          if (h.S & r) {
            ++sides;
            if (h.stage == 2)
              P.word.insert(P.word.end(), {-2, 0, 0});
            else
              P.word.push_back(0);
          }
        assert(sides > 1);
        store(best, move(P));
      };
      submit(query.n, 0);
      if (!(token & RESET) || !(x & h.used))
        continue;
      auto use = [&](int y, int idx) {
        if (!y || y == x)
          return;
        int z = x ^ y;
        if ((x & y) != y && ((x & y) != x || need(machine.digit, z)))
          return;
        if (z & ~live)
          return;
        int n = popcount(unsigned(z));
        if (n < query.n)
          submit(n, idx);
      };
      use(h.used, 3);
      use(token & LOW, (token >> 10) & 3);
    }
  }

  void read(Node h, const Step &s, Price &best, int token) {
    int code = s.code;
    Term a;
    if (code > 0) {
      int k = code & 3, x = code >> 2, u = need(g.G[h.stage].digit, x);
      a = {h.cap - s.child.front().cap, int(u && !k),
           int(h.due == h.d && !(u & 2)),
           popcount(unsigned(k & ~(h.warm | u)))};
    }
    if (code > 0) {
      int x = code >> 2;
      if (h.d >= 3 && (x & 256))
        token = recode(x, 5 - h.d);
      if (h.d == 2)
        token = (x & h.used) ? token | RESET : 0;
    }
    assert(a.r + a.w + a.p == s.paid);
    // Inspect the largest answer first, keep the actual answer order
    // for the program. No pruning by representatives of smaller answers.
    int n = s.child.size(), pivot = 0;
    for (int j = 1; j < n; ++j)
      if (s.child[pivot].S.count() < s.child[j].S.count())
        pivot = j;
    Price own[12];
    const Price *list[12]{};
    for (int j = 0; j < n; ++j) {
      int i = j == 0 ? pivot : j == pivot ? 0 : j;
      list[i] = value(s.child[i], own[i], token);
      if (list[i]->empty())
        return;
    }
    stats[1] += 1;
    Price running{{s.marks, s.paid, license(a, h.stage), {}, {short(code)}}};
    for (int j = 0; j < n; ++j) {
      Price next;
      for (auto &partial : running)
        for (auto &child : *list[j])
          if (partial.marks + child.marks <= 6) {
            Plan u = partial;
            u.branch(child);
            store(next, move(u));
          }
      if (next.empty())
        return;
      running = move(next);
    }
    for (auto &p : running) {
      for (auto &t : p.fees)
        t.add(a);
      store(best, move(p));
    }
  }
  const Price *value(Node h, Price &local, int token) {
    if (g.finish(h))
      return &done;
    bool disclose = (h.stage == 2 && (g.G[3].done(h.S) || g.G[2].done(h.S)));
    if (disclose && g.G[0].done(h.S) && g.G[1].done(h.S))
      return &revealed;
    if (!disclose && (!h.d || h.cap <= 0))
      return &none;
    if (!disclose && h.d == 1) {
      ++stats[2];
      last(h, local, token);
      return &local;
    }
    Key key{h.S, h.used | (h.d << 10) | (h.stage << 13) | (h.warm << 15) |
                     (h.cert << 17) | (h.due << 19) | (h.cap << 21)};
    // A non-compulsory bit once constant can never become eligible again.
    if ((token & LOW) && (token & LOW & ~g.livebits(h.S, h.stage)))
      token &= RESET;
    assert((key.states.c >> 34) == 0);
    key.states.c |= u(token) << 34;
    if (auto p = memo.find(key); p != memo.end())
      return &p->second;
    ++stats[3 + h.d];
    g.options(h, [&](const Step &s) {
      read(h, s, local, token);
      return false;
    });
    if (!local.empty())
      ++stats[8 + h.d - 1];
    return &memo.emplace(key, move(local)).first->second;
  }

  void solve() {
    int n;
    cin >> n;
    assert(n == 1);
    for (auto &X : g.G) {
      X.read();
      X.clash();
      assert(X.L == 10);
      assert(X.obs == g.G[0].obs && X.queries.size() == g.G[0].queries.size());
      for (int j = 0; j < int(X.queries.size()); ++j)
        assert(X.queries[j].mask == g.G[0].queries[j].mask);
    }
    g.mode = 7;
    Node root{2, 4, 0, 1, 0, 3, 18, g.G[0].init};
    Price best;
    int count = 0;
    g.options(root, [&](const Step &s) {
      ++count;
      read(root, s, best, 0);
      return false;
    });
    cout << count << " " << memo.size() << " " << g.one.size() << " "
         << g.two.size();
    for (auto n : stats)
      cout << " " << n;
    cout << "\n";
    for (auto &p : best) {
      cout << p.marks << " " << p.edits << " " << p.scope << " "
           << p.fees.size();
      for (auto &t : p.fees)
        cout << " " << t.b << " " << t.r << " " << t.w << " " << t.p << " "
             << t.lookup;
      for (int k : p.word)
        cout << " " << k;
      cout << "\n";
    }
  }
};
} // namespace
int main() {
  Surface s;
  s.solve();
  return 0;
}
