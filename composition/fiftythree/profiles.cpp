// LIII. Use ranks of the original integer intercepts. Rank zero is absent.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;

using Grid = array<int, 3>;
using Key = array<uint16_t, 27>;
using Rows = vector<Key>;
struct Path {
  int j, k, l;
  int answer[3][4];
};
constexpr int N = 18;
int cost[4][N][N][N], digit[N];

void emit(const Key &a, Rows &policies) {
  auto smaller = [](const Key &x, const Key &y) {
    for (int j = 0; j < 27; j++)
      if (x[j] > y[j])
        return false;
    return true;
  };
  for (const auto &s : policies)
    if (smaller(s, a))
      return;
  for (size_t i = 0; i < policies.size();) {
    if (smaller(a, policies[i])) {
      policies[i] = policies.back();
      policies.pop_back();
    } else
      ++i;
  }
  policies.push_back(a);
}

void merge(const Rows &a, const Rows &b, Rows &out) {
  for (const auto &x : a)
    for (const auto &y : b) {
      Key z;
      for (int j = 0; j < 27; j++)
        z[j] = max(x[j], y[j]);
      emit(z, out);
    }
}

struct Plan {
  int q, r;
  int c0, c1;
  int kind;
  vector<Path> groups[2];
  void produce(Rows &result) const {
    Rows sofar[2];
    for (int g = 0; g < 1 + (q != 0); g++) {
      auto &G = groups[g];
      assert(G.size());
      for (int u = 0; u < 4; u++) {
        int flag = 0;
        for (auto &t : G)
          flag |= 1 << t.answer[1][u];
        if (u && flag != 3)
          continue;
        int reads = (q != 0) + (r != 0) + (u != 0);
        for (int a = 0; a < 3; a++) {
          Key P[2][3]{};
          for (auto &t : G) {
            int d = t.answer[1][u];
            int i = N / 3 * a + t.j;
            int k = N / 3 * (t.answer[2][r] ? c1 : c0) + t.l;
            for (int b = 0; b < 3; b++) {
              int j = N / 3 * b + t.k;
              int slot = digit[i] + digit[j] + digit[k];
              assert(slot < 27);
              auto &v = P[d][b][slot];
              v = max(v, uint16_t(cost[reads][i][j][k]));
            }
          }
          if (!u)
            for (auto &h : P[0])
              emit(h, sofar[g]);
          else
            merge(Rows(P[0], P[0] + 3), Rows(P[1], P[1] + 3), sofar[g]);
        }
      }
    }
    if (!q)
      for (auto &h : sofar[0])
        emit(h, result);
    else
      merge(sofar[0], sofar[1], result);
  }
};

int main() {
  vector<Path> input(48);
  for (auto &t : input) {
    cin >> t.j >> t.k >> t.l;
    for (auto &a : t.answer)
      for (int &x : a)
        cin >> x;
  }
  for (auto &a : cost)
    for (auto &b : a)
      for (auto &c : b)
        for (int &x : c) {
          cin >> x;
          assert(x > 0 && x < 65536);
        }
  vector<Plan> plans;
  for (int q = 0; q < 4; q++)
    for (int r = 0; r < 4; r++)
      for (int c = 0; c < 3; c++)
        for (int d = 0; d < (r ? 3 : 1); d++) {
          Plan p{};
          p.q = q;
          p.r = r;
          p.c0 = c;
          p.c1 = d;
          p.kind = r != 0 && r != 3 && c != d;
          for (auto &t : input)
            p.groups[t.answer[0][q]].push_back(t);
          plans.push_back(p);
        }
  int i, j, k;
  while (cin >> i >> j >> k) {
    digit[i] = 9;
    digit[j] = 3;
    digit[k] = 1;
    Rows R[2];
    for (auto &p : plans)
      p.produce(R[p.kind]);
    cout << i << " " << j << " " << k << " " << R[0].size() << " "
         << R[1].size();
    for (auto &L : R)
      for (auto &e : L)
        for (auto v : e)
          cout << " " << v;
    cout << "\n";
    digit[i] = digit[j] = digit[k] = 0;
  }
}
