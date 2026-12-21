// Static membership panels. Search distinct optional question sets,
// covering the exact family of unresolved observations.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using U = uint64_t;
int pc(U x) { return __builtin_popcountll(x); }
int pos(U x) { return __builtin_ctzll(x); }
struct Search {
  int best = 65;
  U nodes = 0, count = 0, must = ~U(0), can = 0, show = ~U(0);
  void done(U m) {
    int n = pc(m);
    if (n < best) {
      best = n;
      count = 0;
      must = ~U(0);
      can = 0;
      show = ~U(0);
    }
    if (n == best) {
      count++;
      must &= m;
      can |= m;
      show = min(show, m);
    }
  }
  void solve(const vector<U> &es, U m, U banned) {
    nodes++;
    if (es.empty()) {
      done(m);
      return;
    }
    if (pc(m) >= best)
      return;
    U spent = 0, clause = 0;
    int lower = pc(m), width = 65;
    for (U e : es) {
      U z = e & ~banned;
      if (!z)
        return;
      if (!(spent & z)) {
        spent |= z;
        if (++lower > best)
          return;
      }
      if (pc(z) < width) {
        width = pc(z);
        clause = z;
      }
    }
    while (clause) {
      U b = clause & -clause;
      vector<U> next;
      next.reserve(es.size());
      for (U e : es)
        if (!(e & b))
          next.push_back(e);
      solve(next, m | b, banned);
      clause -= b;
      banned |= b;
    }
  }
  void execute() {
    int n;
    cin >> n;
    vector<U> es(n);
    for (auto &e : es)
      cin >> e;
    auto g = es;
    U take = 0;
    while (!g.empty()) {
      array<int, 64> count{};
      for (auto e : g)
        for (U bits = e; bits; bits &= bits - 1)
          count[pos(bits)]++;
      int j = max_element(count.begin(), count.end()) - count.begin();
      take |= U(1) << j;
      g.erase(remove_if(g.begin(), g.end(), [&](U x) { return x & take; }),
              g.end());
    }
    best = pc(take);
    solve(es, 0, 0);
    cout << best << " " << count << " " << must << " " << can << " " << show
         << " " << nodes << endl;
  }
};
int main() {
  int n;
  cin >> n;
  while (n--)
    Search().execute();
}
