// Input residency as a family of fixed time intervals. Retain every
// inclusion-maximal feasible subset, including all endpoint ties.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <set>
#include <vector>
using namespace std;
using Line = array<int, 16>;
using I = __int128;
constexpr int MAX = 48;
constexpr I D = I(100000000000LL) * 100000000000LL;
I X, Y;
struct Plan {
  int kind, mask;
  Line work;
};
vector<Plan> menus[MAX];
struct Form {
  int a, b, c;
  Form operator-(Form r) const { return {a - r.a, b - r.b, c - r.c}; }
  bool operator==(Form r) const { return a == r.a && b == r.b && c == r.c; }
  bool le(Form r) const {
    return a <= r.a && a + b <= r.a + r.b && a + b + c <= r.a + r.b + r.c;
  }
  I value() const { return D * a + X * b + Y * c; }
  Form at(int i) const {
    return i == 0 ? Form{a + b + c, 0, 0} : i == 1 ? *this : Form{a, 0, 0};
  }
};
bool lt(Form q, Form v) {
  if (q == v)
    return false;
  I d = q.value() - v.value();
  assert(d > 200000 || d < -200000);
  return d < 0;
}
using Skyline = vector<Form>;
void insert(Skyline &table, Form q) {
  for (auto v : table)
    if (v.le(q))
      return;
  int i = 0;
  for (int j = 0; j < int(table.size()); j++)
    if (!q.le(table[j]))
      table[i++] = table[j];
  table.resize(i);
  table.push_back(q);
}
int side[256][16];
struct Scenario {
  Line weights;
  Skyline keep;
  Form best[3];
  Form cost(Line const &v) const {
    int a = v[0] * weights[0], b = 0, c = 0;
    for (int i = 1; i < 16; i++)
      ((i & (i - 1)) ? c : b) += weights[i] * v[i];
    return {a, b, c};
  }
};
vector<Scenario> cases;
void load(int j) {
  int n, m;
  cin >> n >> m;
  assert(cin && 0 <= m && m <= 28);
  vector<int> base(n), active(n), which(m);
  Line original;
  for (auto &v : original)
    cin >> v;
  for (auto &v : base)
    cin >> v;
  for (int k = 0; k < m; k++) {
    int id, lo, hi;
    cin >> id >> lo >> hi;
    which[k] = id - 1;
    for (int i = lo; i < hi; i++)
      active[i] |= 1 << k;
  }
  map<int, int> by;
  int maxcost = 0, mincost = 0;
  for (int i = 0; i < n; i++) {
    auto &d = by[active[i]];
    d = max(d, base[i]);
    maxcost = max(maxcost, d + __builtin_popcount(active[i]));
    mincost = max(mincost, d);
  }
  assert(maxcost < MAX);
  vector<pair<int, int>> times;
  for (auto [mask, d] : by) {
    bool seen = false;
    for (auto [s, t] : by)
      if (s != mask && (mask & s) == mask && d <= t)
        seen = true;
    if (!seen)
      times.emplace_back(mask, d);
  }
  sort(times.begin(), times.end(), [](auto u, auto v) {
    return __builtin_popcount(u.first) + u.second >
           __builtin_popcount(v.first) + v.second;
  });
  vector<int> counts(MAX);
  int full = (1 << m) - 1;
  for (int mask = full; mask >= 0; --mask) {
    int peak = mincost, blocked = mask;
    for (auto [bits, b] : times) {
      int d = b + __builtin_popcount(mask & bits);
      if (d > peak)
        peak = d, blocked = mask | bits;
      else if (d == peak)
        blocked |= bits;
    }
    if (blocked != full)
      continue;
    int end = mask == full ? MAX : peak + 1;
    auto work = original;
    for (int w = mask ^ full; w; w &= w - 1)
      work[which[__builtin_ctz(w)]]++;
    Line swapped = {};
    for (int h = 0; h < 16; h++)
      swapped[h ^ 8] = work[h];
    for (int k = peak; k < end; k++) {
      menus[k].push_back({2 * j, mask, work});
      menus[k].push_back({2 * j + 1, mask, swapped});
      counts[k]++;
    }
  }
  cout << "graph " << j << " " << mincost << " " << maxcost;
  for (int k = mincost; k <= maxcost; k++) {
    assert(counts[k]);
    cout << " " << counts[k];
  }
  cout << endl;
}
void solve(int cap) {
  auto &bank = menus[cap];
  if (bank.empty())
    return;
  for (auto &r : cases) {
    r.keep.clear();
    for (auto &v : bank)
      insert(r.keep, r.cost(v.work));
    for (int i = 0; i < 3; i++) {
      Form best = {100000, 0, 0};
      for (auto z : r.keep)
        if (lt(z.at(i), best))
          best = z.at(i);
      r.best[i] = best;
    }
  }
  Form best[3] = {{100000, 0, 0}, {100000, 0, 0}, {100000, 0, 0}};
  vector<int> tied[3];
  int supports = 0;
  for (auto &r : cases)
    supports += r.keep.size();
  for (int j = 0; j < int(bank.size()); j++) {
    auto &plan = bank[j];
    Form cost[3] = {};
    bool alive = true;
    for (auto &row : cases) {
      auto form = row.cost(plan.work);
      for (int i = 0; i < 3; i++) {
        auto g = form.at(i) - row.best[i];
        if (lt(cost[i], g))
          cost[i] = g;
      }
      if ((lt(best[0], cost[0]) || lt(best[0], cost[1])) &&
          (lt(best[1], cost[0]) || lt(best[1], cost[2])) &&
          (lt(best[2], cost[1]) || lt(best[2], cost[2]))) {
        alive = false;
        break;
      }
    }
    if (!alive)
      continue;
    for (int h = 0; h < 3; h++) {
      int i = h / 2, k = 1 + (h > 0);
      auto peak = lt(cost[i], cost[k]) ? cost[k] : cost[i];
      if (lt(peak, best[h]))
        best[h] = peak, tied[h].clear();
      if (best[h] == peak)
        tied[h].push_back(j);
    }
  }
  for (int h = 0; h < 3; h++) {
    // Envelope of the negative losses. Keeping the minimal forms
    // preserves their maximum loss at every 0<=y<=x<=1.
    Skyline opp;
    map<int, pair<int, int>> win;
    for (int j : tied[h]) {
      auto &v = bank[j];
      auto &k = win[v.kind];
      k.first++;
      k.second = v.mask;
      for (auto &r : cases) {
        auto z = r.cost(v.work);
        for (auto q : r.keep)
          insert(opp, q - z);
      }
    }
    cout << "cap " << cap << " " << h << " " << bank.size() << " " << supports
         << " " << best[h].a << " " << best[h].b << " " << best[h].c << " "
         << win.size();
    for (auto [i, z] : win)
      cout << " " << i << " " << z.first << " " << z.second;
    cout << " " << opp.size();
    for (auto f : opp)
      cout << " " << -f.a << " " << -f.b << " " << -f.c;
    cout << endl;
  }
}
int main() {
  int n, r;
  string sx, sy;
  cin >> sx >> sy >> n >> r;
  for (char c : sx)
    X = X * 10 + c - 48;
  for (char c : sy)
    Y = Y * 10 + c - 48;
  cases.resize(r);
  for (auto &v : cases)
    for (int &x : v.weights)
      cin >> x;
  for (int i = 0; i < n; i++)
    load(i);
  for (int k = 1; k < MAX; k++) {
    solve(k);
    if (k + 1 < MAX && menus[k].size() == 2 * n &&
        menus[k + 1].size() == 2 * n) {
      bool stable = true;
      for (int a = k; a < MAX; a++)
        if (int(menus[a].size()) != 2 * n)
          stable = false;
      if (stable)
        break;
    }
  }
}
