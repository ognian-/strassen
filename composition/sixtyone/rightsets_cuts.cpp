#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Points = array<int, 13>;
using Quad = array<int, 4>;
constexpr uint32_t bit(int x) { return 1u << x; }
uint32_t balls[32], farok[32];
vector<Quad> quads;
struct Search {
  Points in, current, best;
  int i, j, h;
  int cap, limit;
  uint64_t nodes;
  array<int, 32> loads{};
  array<uint32_t, 13> options;
  void add(int v, int d) {
    for (auto X = balls[v]; X; X &= X - 1)
      loads[countr_zero(X)] += d;
  }
  // A full receipt excludes all centres in its ball. Every remaining old
  // word outside the resulting domain forces one edit, even before branching.
  void solve(uint32_t left, int changed, uint32_t ok) {
    ++nodes;
    if (!left) {
      best = current;
      limit = changed;
      return;
    }
    uint32_t pick = 0;
    int u = -1, forced = 0, score = 100;
    for (uint32_t A = left; A; A &= A - 1) {
      int t = countr_zero(A);
      auto W = options[t] & ok;
      if (!W)
        return;
      bool move = !(W & bit(in[t]));
      forced += move;
      int pr = popcount(W) + (move ? 0 : 40);
      if (pr < score) {
        score = pr;
        u = t;
        pick = W;
      }
    }
    if (forced + changed >= limit)
      return;
    for (uint32_t X = pick; X;) {
      int v = (X & bit(in[u])) ? in[u] : countr_zero(X);
      X ^= bit(v);
      current[u] = v;
      auto next = ok;
      for (auto Y = balls[v]; Y; Y &= Y - 1) {
        int r = countr_zero(Y);
        if (++loads[r] == cap)
          next &= ~balls[r];
      }
      solve(left ^ bit(u), changed + (v != in[u]), next);
      add(v, -1);
      if (limit <= forced + changed)
        return;
    }
  }
  void go() {
    array<int, 4> T{i, j, h, 18};
    sort(T.begin(), T.end());
    cap = T[0] >= 9 && T[1] >= 13 && T[2] == 16
              ? 3
              : max({4, (18 - T[1] + 1) / 2, 18 - T[2]});
    limit = 14;
    nodes = 0;
    // Try all ordered distance-three quadruples. Rank by mandatory edits
    // from the blind dates alone. All other words remain unrestricted.
    vector<vector<int>> ranked(14);
    for (int z = 0; z < (int)quads.size(); ++z) {
      int debt = 0, p = 0;
      uint32_t ok = ~0u;
      for (int t = 0; t < 13; ++t) {
        if (t + 6 == T[p]) {
          auto u = quads[z][p++];
          debt += u != in[t];
          ok &= farok[u];
        } else
          debt += !(ok & bit(in[t]));
      }
      ranked[debt].push_back(z);
    }
    for (int d = 0; d < limit; ++d)
      for (int z : ranked[d]) {
        if (d >= limit)
          break;
        int p = 0;
        uint32_t ok = ~0u;
        uint32_t left = 8191;
        int charge = 0;
        for (int t = 0; t < 13; ++t) {
          if (t + 6 == T[p]) {
            auto u = quads[z][p++];
            current[t] = u;
            charge += in[t] != u;
            ok &= farok[u];
            left ^= bit(t);
            add(u, 1);
          } else
            options[t] = ok;
        }
        solve(left, charge, ~0u);
        for (auto u : quads[z])
          add(u, -1);
      }
    cout << cap << ' ' << limit << ' ' << nodes;
    for (int t : best)
      cout << ' ' << t;
    cout << '\n';
  }
};
int main() {
  for (int x = 0; x < 32; ++x)
    for (int y = 0; y < 32; ++y) {
      int d = popcount(unsigned(x ^ y));
      if (d <= 1)
        balls[x] |= bit(y);
      if (d >= 3)
        farok[x] |= bit(y);
    }
  for (int x = 0; x < 32; ++x)
    for (auto A = farok[x]; A; A &= A - 1) {
      int y = countr_zero(A);
      for (auto B = farok[x] & farok[y]; B; B &= B - 1) {
        int u = countr_zero(B);
        for (auto C = farok[x] & farok[y] & farok[u]; C; C &= C - 1)
          quads.push_back({x, y, u, countr_zero(C)});
      }
    }
  Search S;
  while (cin >> S.i >> S.j >> S.h) {
    for (auto &x : S.in)
      cin >> x;
    S.go();
  }
}
