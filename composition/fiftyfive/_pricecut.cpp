// Meet at the cut just after the seventh fixed call. Asymmetric charges
// remain nonnegative and total the true number of steps on an exact return.
#include "../fiftythree/loans.hpp"
#include <deque>
#include <unordered_map>

using namespace loans;
namespace {
struct Hash {
  size_t operator()(const State &s) const {
    size_t h = s.n + 49 * s.k;
    for (int i = 0; i < s.n + s.m; i++)
      h = (h ^ (s.v[i] + 1)) * 0x9e3779b97f4a7c15ull;
    return h ^ (h >> 37);
  }
};
struct Same {
  bool operator()(const State &s, const State &t) const {
    return t.k == s.k && t.n == s.n && t.m == s.m &&
           equal(t.v, t.v + t.n + t.m, s.v);
  }
};
using Distances = unordered_map<State, int, Hash, Same>;
unordered_map<uint64_t, int> fee;
constexpr int cut = 7;
uint64_t label(int x, int y) { return (uint64_t(min(x, y)) << 22) + max(x, y); }
int cost(int x, int y, bool opening) {
  auto it = fee.find(label(x, y));
  return it == fee.end() ? 1 : 1 + (opening ? it->second : -it->second);
}

void forward(const State &s, auto add) {
  s.branches(true, [&](State &t, Move z) {
    while (t.k < cut) {
      Move u = seq[t.k];
      if (t.missing(u) || t.blocked(u.c, u.a, u.n == 2 ? u.b : -1) ||
          (u.n == 1 && t.blocked(u.b, u.a)))
        break;
      t.act(u);
      ++t.k;
    }
    add(t, z.n == 2 ? cost(z.a, z.b, true) : cost(z.b, z.c, false));
  });
}

void reverse_step(const State &t, auto add) {
  // Reverse a fixed call. No constraints on the next step are added.
  Move z = seq[t.k - 1], prev{3 - z.n, z.c, z.b, z.a};
  if (!t.missing(prev) &&
      !t.blocked(prev.c, prev.a, prev.n == 2 ? prev.b : -1) &&
      (prev.n == 2 || !t.blocked(prev.b, prev.a))) {
    State p = t;
    p.act(prev);
    --p.k;
    add(p, 0);
  }
  // Reverse an auxiliary payment. Its predecessor must have stalled.
  for (int i = 0; i < t.n; i++) {
    int a = t.v[i];
    if (protect[a])
      continue;
    for (int j = 0; j < i; j++) {
      int b = t.v[j];
      if (protect[b])
        continue;
      int u = join(a, b);
      if (u < 0 || t.blocked(u, a, b))
        continue;
      State p = t;
      p.act({2, a, b, u});
      p.open(u);
      State r = p;
      r.step();
      if (r.k == p.k)
        add(p, cost(a, b, false));
    }
  }
  // Reverse a noninitial opening. The predecessor lacked a fixed input.
  if (t.k == 16)
    return;
  Move next = seq[t.k];
  for (int i = t.n; i < t.n + t.m; i++) {
    int u = t.v[i];
    if (!t.has(u) || (i != t.n && u == t.v[i - 1]))
      continue;
    for (int j = 0; j < 3; j++)
      for (auto [r, l] : spl[fac(u, j)]) {
        int a = repl(u, j, r), b = repl(u, j, l);
        if (protect[a] || protect[b] || column(a) == column(b) ||
            t.blocked(a, u) || t.blocked(b, u) || t.owes(a) || t.owes(b))
          continue;
        if (a == next.a || b == next.a ||
            (next.n == 2 && (a == next.b || b == next.b)))
          continue;
        State p = t;
        p.close(u);
        p.act({1, u, a, b});
        if (p.missing(next))
          add(p, cost(a, b, true));
      }
  }
}

Distances search(State root, bool reverse, int limit) {
  Distances seen, reached;
  vector<deque<const State *>> q(limit + 1);
  auto insert = [&](const State &t, int d) {
    if (d > limit)
      return;
    auto [it, newstate] = seen.emplace(t, d);
    if (!newstate && it->second <= d)
      return;
    it->second = d;
    q[d].push_back(&it->first);
  };
  insert(root, reverse ? 0 : cost(loan.a, loan.b, true));
  for (int d = 0; d <= limit; d++) {
    int hist[17] = {};
    while (!q[d].empty()) {
      auto p = q[d].front();
      q[d].pop_front();
      const State &s = *p;
      if (seen.at(s) != d)
        continue;
      hist[s.k]++;
      auto add = [&](const State &t, int w) {
        assert(w >= 0 && w <= 2);
        insert(t, d + w);
      };
      if (s.k == cut)
        reached.emplace(s, d);
      else if (reverse)
        reverse_step(s, add);
      else
        forward(s, add);
    }
    cout << reverse << " " << d;
    for (auto count : hist)
      cout << " " << count;
    cout << "\n";
  }
  return reached;
}
// For the two dictionary controls signed costs can be negative.
// Check exact distance labels only on states lying on complete paths.
struct Arc {
  int a, b, w, q;
};
using Starts = vector<pair<int, int>>;
constexpr int inf = 100000000;

void limited(const State &terminal) {
  int budget, l;
  cin >> budget >> l;
  unordered_map<uint64_t, int> number;
  vector<int> price(l + 1);
  for (int j = 1; j <= l; j++) {
    int x, y;
    cin >> x >> y >> price[j];
    assert(cin && 0 <= x && x < y && y < (1 << 22) && abs(price[j]) < 1000 &&
           join(x, y) >= 0);
    number.emplace(label(x, y), j);
  }
  assert(int(number.size()) == l);
  int t = number.at(label(loan.a, loan.b));
  vector<Arc> E{{0, 1, 2 - price[t], t}};
  vector<State> states{{}, first};
  Distances idx{{first, 1}};
  for (int j = 1; j < int(states.size()); j++) {
    State s = states[j];
    s.branches(true, [&](State &v, Move z) {
      auto it = number.find(z.n == 2 ? label(z.a, z.b) : label(z.b, z.c));
      if (it == number.end())
        return;
      int sign = z.n == 2 ? 1 : -1;
      int q = it->second;
      v.step();
      auto [p, fresh] = idx.emplace(v, states.size());
      if (fresh)
        states.push_back(v);
      E.push_back({j, p->second, 2 - sign * price[q], sign * q});
    });
  }
  int n = states.size(), end = idx.at(terminal);
  cout << n << " " << E.size() << " ";
  // Remove unreachable-to-terminal states before computing prices.
  vector<vector<int>> reverse(n);
  for (auto e : E)
    reverse[e.b].push_back(e.a);
  vector<int> core{end};
  vector<bool> live(n);
  live[end] = true;
  for (size_t i = 0; i < core.size(); i++)
    for (int x : reverse[core[i]])
      if (!live[x]) {
        live[x] = true;
        core.push_back(x);
      }
  erase_if(E, [&](Arc e) { return !live[e.b]; });
  cout << E.size() << " ";
  while (true) {
    vector<vector<int>> F(n), G(n), J(2 * l + 1);
    for (int i = 0; i < int(E.size()); i++) {
      auto e = E[i];
      F[e.a].push_back(i);
      G[e.b].push_back(i);
      J[e.q + l].push_back(i);
    }
    auto dist = [&](bool rev, const Starts &seeds) {
      vector<int> D(n, inf);
      vector<bool> in(n);
      deque<int> Q;
      auto push = [&](int i, int w) {
        assert(w >= -inf / 2 && w <= inf / 2);
        if (w < D[i]) {
          D[i] = w;
          if (!in[i]) {
            in[i] = true;
            Q.push_back(i);
          }
        }
      };
      for (auto [i, w] : seeds)
        push(i, w);
      while (!Q.empty()) {
        int u = Q.front();
        Q.pop_front();
        in[u] = false;
        for (int h : (rev ? G[u] : F[u])) {
          auto e = E[h];
          push(rev ? e.a : e.b, D[u] + e.w);
        }
      }
      return D;
    };
    auto A = dist(false, {{0, 0}}), B = dist(true, {{end, 0}});
    if (A[end] > budget) {
      cout << "-1\n";
      return;
    }
    vector<Arc> keep;
    for (auto e : E)
      if (A[e.a] + e.w + B[e.b] <= budget)
        keep.push_back(e);
    if (keep.size() < E.size()) {
      E.swap(keep);
      continue;
    }
    vector<bool> ok(E.size());
    for (int j = 0; j <= 2 * l; j++)
      if (!J[j].empty()) {
        Starts from, to;
        for (int i : J[j]) {
          auto e = E[i];
          from.emplace_back(e.b, A[e.a] + e.w);
          to.emplace_back(e.a, B[e.b] + e.w);
        }
        auto C = dist(false, from), D = dist(true, to);
        for (int i : J[2 * l - j]) {
          auto e = E[i];
          if (C[e.a] + e.w + B[e.b] <= budget ||
              A[e.a] + e.w + D[e.b] <= budget)
            ok[i] = true;
        }
      }
    keep.clear();
    for (size_t i = 0; i < E.size(); i++)
      if (ok[i])
        keep.push_back(E[i]);
    cout << A[end] << " " << E.size() << " " << keep.size() << " ";
    assert(keep.size() < E.size());
    E.swap(keep);
  }
}
} // namespace

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  setup();
  assert(first.k == 2);
  int n;
  cin >> n;
  while (n--) {
    int a, b, w;
    cin >> a >> b >> w;
    assert(cin && a >= 0 && a < b && b < (1 << 22) && join(a, b) >= 0 &&
           (w == -1 || w == 1));
    auto record = fee.emplace(label(a, b), w);
    assert(record.second);
  }
  State terminal;
  terminal.k = 16;
  terminal.n = 31;
  for (int i = 0; i < 31; i++)
    cin >> terminal.v[i];
  assert(cin);
  auto A = search(first, false, 53), B = search(terminal, true, 7);
  int count = 0;
  for (auto &[s, d] : A) {
    State next = s;
    next.step();
    assert(d == 53 && next.k > cut);
    count += B.count(s);
  }
  for (const auto &it : B)
    assert(it.second == 7);
  cout << A.size() << " " << B.size() << " " << count << "\n";
  for (int i = 0; i < 5; i++)
    limited(terminal);
}
