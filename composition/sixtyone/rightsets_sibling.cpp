#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using B = unsigned long long;
struct Set {
  B a, b, c;
  bool operator==(Set const &y) const {
    return a == y.a && b == y.b && c == y.c;
  }
  bool subset(Set y) const { return !(a & ~y.a) && !(b & ~y.b) && !(c & ~y.c); }
  Set operator&(Set y) const { return {a & y.a, b & y.b, c & y.c}; }
  bool nonempty() const { return a || b || c; }
  int size() const { return popcount(a) + popcount(b) + popcount(c); }
};
using Tree = vector<int>;
vector<Set> goals[4];
Set bins[1024][6], target;
int delay, address, axis[5], keep_[5], spent[5];
long long states[6], trials[6];
bool done(Set g, int i) {
  for (auto t : goals[i])
    if (g.subset(t))
      return true;
  return false;
}
int live(Set g) {
  int r = 256;
  for (int k = 1; k <= 512; k *= 2)
    if (k != 256 && (g & bins[k][0]).nonempty() && (g & bins[k][1]).nonempty())
      r |= k;
  return r;
}
vector<int> order, legal[1024];
int fork(Set g, int q, Set *out) {
  int n = 0;
  for (auto bin : bins[q]) {
    Set t = bin & g;
    if (t.nonempty())
      out[n++] = t;
  }
  return n;
}
// All calls away from the appointed path inherit no permission to use a
// register or mark. Once they inherit a common address it stays fixed.
struct Value {
  int bill, cap;
  Tree tree;
};
using Key = array<B, 11>;
map<Key, Value> known;
int branch(Set, int, int, int, int, int, int, int, bool, bool, Tree &, int);
int next(Set g, int i, int d, int used, int w, int c, int due, int room,
         bool on, bool freeze, Tree &tree, int cap) {
  if (on || d < 3 || cap < 0)
    return branch(g, i, d, used, w, c, due, room, on, freeze, tree, cap);
  Key k{g.a,
        g.b,
        g.c,
        B(i),
        B(d),
        B(used),
        B(w),
        B(c),
        B(due),
        B(room),
        B(freeze ? address : 0)};
  auto it = known.find(k);
  if (it != known.end()) {
    auto &v = it->second;
    if (v.bill <= cap) {
      tree = v.tree;
      return v.bill;
    }
    if (v.cap >= cap)
      return 999;
  }
  int b = branch(g, i, d, used, w, c, due, room, on, freeze, tree, cap);
  known[k] = {b, cap, tree};
  return b;
}
int branch(Set g, int i, int d, int used, int w, int c, int due, int room,
           bool on, bool freeze, Tree &tree, int cap) {
  if (cap < 0 || room < 0)
    return 999;
  if (i == 2 && (done(g, 2) || done(g, 3))) {
    assert(!on);
    tree = {-2};
    int bill = 0;
    for (int a : {0, 1}) {
      Tree arm;
      int k =
          next(g, a, d, used, w, c, due, room, false, freeze, arm, cap - bill);
      if (k == 999)
        return 999;
      bill += k;
      tree.insert(tree.end(), arm.begin(), arm.end());
    }
    return bill;
  }
  if (i < 2 && done(g, i)) {
    tree = {0};
    return 0;
  }
  if (!d || !room)
    return 999;
  states[d]++;
  int best = 999;
  int L = live(g);
  int force = on ? axis[5 - d] : d == 2 && freeze ? address : 0;
  for (int option = 0; option < int(legal[L].size()); ++option) {
    if (force && option)
      break;
    int x = force ? force : legal[L][option];
    if (x & ~L)
      continue;
    int raw = popcount(unsigned(x)), need = (x >> 9) + 2 * ((x >> 8) & 1);
    bool reset = used & x;
    if (reset && d >= 4)
      continue;
    if (!on && (raw + bool(need) > room || (reset && (need & w & ~c))))
      continue;
    int omit = due == d && !(need & 2);
    if (!on && omit > cap)
      continue;
    Set A[6];
    int n = fork(g, x, A);
    if (n < 2)
      continue;
    trials[d]++;
    int U = reset ? x : used | x;
    int D = max(0, due - int(bool(need & 2) || omit));
    bool last = false;
    for (int goal = 0; goal <= 3; ++goal) {
      // Try no edit first by keeping exactly requested flags.
      int k = goal ^ need;
      if (on && k != keep_[5 - d])
        continue;
      int p = raw + bool(k | need) + popcount(unsigned((k | need) & ~w));
      int marked = reset ? ((k | need) & w & ~c) : 0;
      if (on)
        p = spent[5 - d];
      if (!on && marked)
        continue;
      int v = omit + (need && k == 0) + popcount(unsigned(k & ~(w | need)));
      if (p > room || v > cap)
        continue;
      int C = (reset ? w & ~c : c) & k;
      Tree R = {x, k};
      int h = 0;
      for (; h < n; ++h) {
        bool chosen = on && d > 1 && target.subset(A[h]);
        Tree branch;
        int b = next(A[h], i, d - 1, U, k, C, D, room - p, chosen,
                     freeze && (chosen || d <= 5 - delay), branch, cap - v);
        if (b == 999)
          break;
        v += b;
        R.insert(R.end(), branch.begin(), branch.end());
      }
      if (h == n) {
        tree = move(R);
        best = v;
        cap = best - 1;
        if (!best || on)
          return best;
      } else if (d == 1) {
        last = true;
        break;
      }
    }
    if (last)
      continue;
  }
  return best;
}
int main() {
  for (int i = 1; i < 1024; ++i)
    order.push_back(i);
  stable_sort(order.begin(), order.end(), [](int a, int b) {
    return popcount(unsigned(a)) + bool(a & 768) <
           popcount(unsigned(b)) + bool(b & 768);
  });
  for (int L = 1; L <= 1023; ++L)
    for (int x : order)
      if (!(x & ~L))
        legal[L].push_back(x);
  for (auto &G : goals) {
    int n;
    cin >> n;
    for (int i = 0; i < n; ++i) {
      Set T;
      cin >> T.a >> T.b >> T.c;
      G.push_back(T);
    }
  }
  for (int j = 0; j < 162; ++j) {
    int x;
    cin >> x;
    for (int q = 1; q <= 1023; ++q) {
      auto &S = bins[q][popcount(unsigned(q & x))];
      (j < 64 ? S.a : j < 128 ? S.b : S.c) |= 1ULL << (j % 64);
    }
  }
  int idx, room, cap;
  while (cin >> idx >> delay >> address >> room >> cap >> target.a >>
         target.b >> target.c) {
    for (auto &x : axis)
      cin >> x;
    for (auto &x : keep_)
      cin >> x;
    for (auto &x : spent)
      cin >> x;
    fill(begin(states), end(states), 0);
    fill(begin(trials), end(trials), 0);
    Tree tree;
    int bill = next({~0ULL, ~0ULL, (1ULL << 34) - 1}, 2, 5, 0, 1, 0, 3, room,
                    true, true, tree, cap);
    cout << idx << " " << address << " " << bill;
    for (long long v : states)
      cout << " " << v;
    for (long long v : trials)
      cout << " " << v;
    if (bill != 999)
      for (int j : tree)
        cout << " " << j;
    cout << endl;
  }
}
