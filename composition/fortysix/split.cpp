// Two exchanges while split. Enumerate ordered choices of the child
// and of the two shears. Keep the 15th slot for the extra term.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <set>
using namespace std;
using Term = array<int, 3>;
using State = array<Term, 15>;
using W = __uint128_t;
W goal, tests[3];
W outer(Term x) {
  W w = 0;
  for (unsigned b = x[1]; b; b &= b - 1)
    w |= W(x[2]) << (9 * countr_zero(b));
  return w;
}
bool covered(const State &s, int n) {
  int bad = 0;
  for (int i = 0; i < n; ++i) {
    auto w = outer(s[i]);
    for (int j = 0; j < 3; j++) {
      W v = w & tests[j];
      if ((popcount(uint64_t(v)) ^ popcount(uint64_t(v >> 64))) & 1)
        bad |= 1 << j;
    }
    if (bad == 7)
      return false;
  }
  return true;
}
bool cheap(W w, int cap) {
  if (!cap)
    return !w;
  int r = 0;
  for (; w; w >>= 9) {
    int x = w & 511;
    if (x && r && x != r)
      return false;
    if (x)
      r = x;
  }
  return true;
}
int main() {
  auto read = []() {
    uint64_t a, b;
    cin >> a >> b;
    return (W(a) << 64) | b;
  };
  goal = read();
  for (auto &f : tests)
    f = read();
  int n;
  set<State> seen;
  while (cin >> n) {
    State s{};
    for (int i = 0; i < n; i++)
      for (auto &x : s[i])
        cin >> x;
    assert(covered(s, n));
    long long first = 0, second = 0, merges = 0, fresh = 0, esc = 0, lifts = 0,
              win = 0;
    State example{};
    array<int, 11> trace{};
    int length = 0;
    auto both = [](State t, int i, int j, auto f) {
      int l = -1;
      for (int k = 0; k < 3; k++)
        if (t[i][k] == t[j][k]) {
          if (l != -1)
            return;
          l = k;
        }
      if (l < 0)
        return;
      for (int h : {1, 2}) {
        auto q = t;
        q[i][(l + h) % 3] ^= t[j][(l + h) % 3];
        q[j][(l + 3 - h) % 3] ^= t[i][(l + 3 - h) % 3];
        f(q, h);
      }
    };
    for (int i = 0; i < n; i++)
      for (int k = 0; k < 3; k++)
        for (int a = 1; a < 512; a++) {
          if (a == s[i][k] || (!k && (a & 16)))
            continue;
          auto u = s;
          u[n] = s[i];
          u[n][k] ^= a;
          u[i][k] = a;
          for (int j = 0; j < n; j++)
            if (i != j)
              both(u, i, j, [&](State v, int h) {
                first++;
                int hot = (1 << i) | (1 << j) | (1 << n);
                for (int b : {i, j, n})
                  for (int c = 0; c <= n; c++)
                    if (c != b && (c > b || !(hot >> c & 1)))
                      both(v, b, c, [&](State w, int g) {
                        second++;
                        int mask = hot | (1 << c);
                        for (int d = 0; d <= n; d++)
                          if (mask >> d & 1)
                            for (int e = 0; e <= n; e++)
                              if (d != e && (e > d || !(mask >> e & 1))) {
                                int l = -1, nd = 0;
                                for (int t = 0; t < 3; t++)
                                  if (w[d][t] != w[e][t]) {
                                    l = t;
                                    nd++;
                                  }
                                if (nd > 1)
                                  continue;
                                merges++;
                                State z{};
                                int m = 0;
                                for (int t = 0; t <= n; t++)
                                  if (t != d && t != e)
                                    z[m++] = w[t];
                                if (nd) {
                                  z[m] = w[d];
                                  z[m++][l] ^= w[e][l];
                                }
                                sort(z.begin(), z.begin() + m);
                                if (!seen.insert(z).second)
                                  continue;
                                fresh++;
                                if (!covered(z, m)) {
                                  if (!esc) {
                                    example = z;
                                    length = m;
                                    trace = {i, k, a, j, h, b, c, g, d, e, m};
                                  }
                                  esc++;
                                } else if (m == 14)
                                  continue;
                                lifts++;
                                W r = goal;
                                for (unsigned f = 0; f < (1u << m); f++) {
                                  if (f)
                                    r ^= outer(z[countr_zero(f)]);
                                  if (cheap(r, 14 - m)) {
                                    win++;
                                    break;
                                  }
                                }
                              }
                      });
              });
        }
    cout << first << " " << second << " " << merges << " " << fresh << " "
         << esc << " " << lifts << " " << win;
    if (esc) {
      for (auto x : trace)
        cout << " " << x;
      for (int i = 0; i < length; i++)
        for (int x : example[i])
          cout << " " << x;
    }
    cout << endl;
  }
}
