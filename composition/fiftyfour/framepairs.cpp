// Exhaust every projective two-anchor frame over the supplied fields.
// A and C are subspaces, represented by 0..q for a line (x,1), infinity (1,0),
// q+1 for the plane, q+2 for zero. Only the first mixed A line is normalized.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

using word = uint64_t;
using line = std::array<int, 2>;
using frame = std::array<int, 10>;
using matrix = std::array<int, 4>;
using six = std::array<int, 6>;

int q, plane, zero;
int inv[10], neg[10], width[12], plusf[10][10], times[10][10];
line v[10];
six cols[10][12];
const char alphabet[] = "0123456789AB";
word lefts, accepted;
frame A, C;
struct lookup {
  word cost[10][10][12];
};
std::vector<lookup> tests;

inline int dot(int a, int b, int c, int d) {
  return plusf[times[a][b]][times[c][d]];
}
bool basis(const frame &a) {
  std::array<six, 6> echelon{};
  for (int x = 0; x <= q; ++x)
    for (int j = 0; j < width[a[x]]; ++j) {
      six t = cols[x][a[x] == plane ? (j == 0 ? q : 0) : a[x]];
      for (int p = 0;; ++p) {
        if (p == 6)
          return false;
        if (!t[p])
          continue;
        if (!echelon[p][p]) {
          echelon[p] = t;
          break;
        }
        int u = neg[times[t[p]][inv[echelon[p][p]]]];
        for (int k = p + 1; k < 6; ++k)
          t[k] = plusf[t[k]][times[u][echelon[p][k]]];
      }
    }
  return true;
}

int rank(int a, int c, int d, int e) {
  if (a == zero || c == zero)
    return 0;
  if (a == plane && c == plane)
    return (d != 0) + (e != 0);
  if (a == plane || c == plane) {
    auto z = v[a == plane ? c : a];
    return (z[0] && d) || (z[1] && e);
  }
  return dot(times[v[a][0]][v[c][0]], d, times[v[a][1]][v[c][1]], e) != 0;
}
int wedge(line x, line y) { return dot(x[0], y[1], neg[x[1]], y[0]); }

lookup create(matrix R) {
  lookup tab{};
  for (int y = 0; y <= q; ++y)
    for (int x = 0; x <= q; ++x) {
      line u = {dot(R[0], v[x][0], R[1], v[x][1]),
                dot(R[2], v[x][0], R[3], v[x][1])};
      int d = wedge(v[y], v[x]), e = wedge(v[y], u);
      for (int a = 0; a <= zero; ++a)
        for (int c = 0; c <= plane; ++c)
          tab.cost[y][x][a] |= word(rank(a, c, d, e)) << (4 * c);
    }
  return tab;
}

void finish(int test, const frame &allow, int i, int count,
            const std::array<int, 11> &tail) {
  if (count > 6 || count + tail[i] < 6)
    return;
  if (i > q) {
    if (!basis(C))
      return;
    ++accepted;
    std::cout << test << ' ';
    for (int j = 0; j <= q; ++j)
      std::cout << alphabet[A[j]];
    std::cout << ' ';
    for (int j = 0; j <= q; ++j)
      std::cout << alphabet[C[j]];
    std::cout << '\n';
    return;
  }
  for (unsigned int m = allow[i]; m; m &= m - 1) {
    C[i] = std::countr_zero(m);
    finish(test, allow, i + 1, count + width[C[i]], tail);
  }
}

void solve() {
  if (!basis(A))
    return;
  ++lefts;
  for (int k = 0; k < int(tests.size()); ++k) {
    auto &T = tests[k];
    frame allow{};
    std::array<int, 11> tail{};
    for (int y = q; y >= 0; --y) {
      word packed = 0;
      // Each nibble is a sum of local ranks, at most six.
      for (int x = 0; x <= q; ++x)
        packed += T.cost[y][x][A[x]];
      int ok = 1 << zero;
      for (int c = 0; c <= plane; ++c) {
        int f = (packed >> (4 * c)) & 15;
        assert(f >= 2 * width[c]);
        ok |= (f == 2 * width[c]) << c;
      }
      allow[y] = ok;
      int m = (ok & (1 << plane)) ? 2 : (ok != (1 << zero) ? 1 : 0);
      tail[y] = tail[y + 1] + m;
    }
    finish(k, allow, 0, 0, tail);
  }
}

void walk(int i, int rem, bool normalized) {
  if (!rem) {
    for (int j = i; j <= q; ++j)
      A[j] = zero;
    solve();
    return;
  }
  if (2 * (q + 1 - i) < rem)
    return;
  for (int c = 0; c <= zero; ++c) {
    if (width[c] > rem)
      continue;
    bool mixed = 0 < c && c < q;
    if (!normalized && mixed && c != 1)
      continue;
    A[i] = c;
    walk(i + 1, rem - width[c], normalized || mixed);
  }
}
int main() {
  std::ios::sync_with_stdio(false);
  int n;
  if (!(std::cin >> q >> n) || q < 2 || q > 9)
    return 1;
  plane = q + 1;
  zero = q + 2;
  for (int i = 0; i < q; ++i)
    for (int j = 0; j < q; ++j) {
      if (q == 4 || q == 8 || q == 9) {
        if (!(std::cin >> plusf[i][j] >> times[i][j]))
          return 2;
      } else {
        plusf[i][j] = (i + j) % q;
        times[i][j] = (i * j) % q;
      }
      if (!plusf[i][j])
        neg[i] = j;
      if (times[i][j] == 1)
        inv[i] = j;
    }
  for (int c = 0; c <= q; ++c) {
    v[c] = c < q ? line{c, 1} : line{1, 0};
    width[c] = 1;
  }
  width[plane] = 2;
  for (int i = 0; i <= q; ++i)
    for (int c = 0; c <= q; ++c) {
      auto [x, y] = v[i];
      for (int j = 0; j < 2; ++j) {
        cols[i][c][j] = times[times[x][x]][v[c][j]];
        cols[i][c][2 + j] = times[times[x][y]][v[c][j]];
        cols[i][c][4 + j] = times[times[y][y]][v[c][j]];
      }
    }
  while (n--) {
    matrix R;
    for (int &a : R)
      std::cin >> a;
    tests.push_back(create(R));
  }
  walk(0, 6, false);
  std::cout << -1 << ' ' << lefts << ' ' << accepted << '\n';
}
