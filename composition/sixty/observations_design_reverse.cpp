#include <algorithm>
#include <cassert>
#include <cstdio>
#include <vector>
using namespace std;
using mask = __uint128_t;
using z = unsigned long long;
struct word {
  int q[10]{};
};
mask V[300];
z E[300][5];
int nodes;
bool link(int i, int j) { return (E[i][j >> 6] >> (j & 63)) & 1; }
int wt(mask v) {
  return __builtin_popcountll(v) + __builtin_popcountll(v >> 64);
}
int bit(mask v) {
  return z(v) ? __builtin_ctzll(v) : 64 + __builtin_ctzll(v >> 64);
}
// Minimal covers of the exceptional part with b spare tiles.
struct Find {
  int t, need;
  int data[81][290], counts[81]{}, deny[300]{};
  bool fit[300]{};
  mask target;
  word cur;
  vector<word> out;
  bool visit(mask rem, int depth, int price, int hit) {
    ++nodes;
    if (depth == t) {
      if (rem || hit < need)
        return false;
      for (int i = 0; i < t; i++) {
        mask lone = V[cur.q[i]] & target;
        for (int j = 0; j < t; j++)
          if (i != j)
            lone &= ~V[cur.q[j]];
        if (!lone)
          return false;
      }
      out.push_back(cur);
      return true;
    }
    if (!rem || t - depth < need - hit)
      return false;
    int x = -1, a = 999;
    for (mask z = rem; z; z &= z - 1) {
      int b = bit(z);
      if (counts[b] < a) {
        x = b;
        a = counts[b];
      }
    }
    assert(x >= 0);
    int stack[290], s = 0;
    for (int j = 0; j < a; j++) {
      int i = data[x][j];
      if (deny[i])
        continue;
      // An eligible partner sees at least one cell outside this part.
      int loss = 9 - wt(V[i] & rem);
      if (price < loss || price - loss < need - hit - int(fit[i]))
        continue;
      cur.q[depth] = i;
      visit(rem & ~V[i], depth + 1, price - loss, hit + fit[i]);
      // The earliest tile serving the pivot is unique.
      deny[i] = 1;
      stack[s++] = i;
    }
    for (int i = 0; i < s; i++)
      deny[stack[i]] = 0;
    return true;
  }
  Find(int m, int b, vector<word> &A, vector<word> &B) {
    t = m + b;
    target = 0;
    need = b == 1 ? 1 : (m == 5 ? 7 : 6);
    for (int j = 0; j < m; j++)
      target |= V[A[0].q[j]];

    for (int i = 0; i < 289; ++i) {
      for (auto &c : B)
        for (int j = 0; j < 9 - m; ++j)
          fit[i] |= link(i, c.q[j]);
      if (need == t && !fit[i])
        continue;
      for (mask w = target & V[i]; w; w &= w - 1) {
        int x = bit(w);
        data[x][counts[x]++] = i;
      }
    }
    if (m > 0 && m < 9)
      visit(target, 0, 9 * b, 0);
  }
};
// Group disjoint leaves. Pairwise agreements relax physical triples.
struct Pack {
  int p[20], c[20], n = 0;

  void add(word w, int r, int t) {
    for (int i = 0; i < r; i++) {
      p[n] = w.q[i];
      c[n] = t;
      n++;
    }
  }
  int mask[20]{};
  // class 0 P=auxiliary row, 1 Q=auxiliary col, 2 ordinary col y, 3 ordinary
  // row z For doubled rows 3 is the second ordinary column, 1 unused.
  bool crossing;
  // m is the available set, h the saving, x,y,z the local savings
  // budgets, and d the remaining allowance for duplicated lines.
  bool test(int m, int h, int x, int y, int z, int d) {
    if (h >= 7)
      return true;
    if (__builtin_popcount(m) < 2 * (7 - h) - d)
      return false;
    int I = -1, a = 999;
    for (int w = m; w; w &= w - 1) {
      int i = __builtin_ctz(w);
      int deg = __builtin_popcount(mask[i] & m);
      if (deg < a) {
        a = deg;
        I = i;
      }
      if (deg == 0)
        break;
    }
    if (I < 0)
      return false;
    int r = m ^ (1 << I);
    if (test(r, h, x, y, z, d))
      return true;
    auto pair = [&](int i, int j, int k) {
      int X = x, Y = y, Z = z, D = d;
      int a = min(c[i], c[j]), b = max(c[i], c[j]);
      if (a == b) {
        --D;
        if (!crossing) {
          --X;
          --Y;
        } else if (a == 0) {
          --X;
          --Y;
        } else {
          --X;
          --Z;
        }
        if (k >= 0) {
          int t = c[k];
          if (t == 0 || t == 1)
            --X;
          else if (t == 2)
            --Y;
          else if (crossing)
            --Z;
          else
            --X;
        }
      } else if (a == 0 && b == 1)
        --X;
      else if (b == 2)
        --Y;
      else if (crossing)
        --Z;
      else
        --X;
      if (min(min(X, Y), min(Z, D)) < 0)
        return false;
      return test(m ^ (1 << i) ^ (1 << j) ^ (k < 0 ? 0 : 1 << k),
                  h + 1 + int(k >= 0), X, Y, Z, D);
    };
    // Try all pairs containing I and all triangles in the compatibility graph.
    for (int w = r & mask[I]; w; w &= w - 1) {
      int j = __builtin_ctz(w);
      if (pair(I, j, -1))
        return true;
      if (d) {
        for (int F = (w & (w - 1)) & mask[j]; F; F &= F - 1) {
          int k = __builtin_ctz(F);
          if (c[I] == c[j] && c[I] != c[k]) {
            if (pair(I, j, k))
              return true;
          } else if (c[I] == c[k] && c[I] != c[j]) {
            if (pair(I, k, j))
              return true;
          } else if (c[j] == c[k] && c[I] != c[j]) {
            if (pair(j, k, I))
              return true;
          }
        }
      }
    }
    return false;
  }
  bool solve(bool b) {
    crossing = b;
    int L = 0;
    for (int i = 0; i < n; i++)
      for (int j = 0; j < i; j++) {
        int a = min(c[i], c[j]), b = max(c[i], c[j]);
        if (a > 1 || !link(p[i], p[j]))
          continue;
        if (crossing && ((a == 1 && b == 2) || (a == 0 && b == 3)))
          continue;
        if (!crossing && a != 0)
          continue;
        mask[i] |= 1 << j;
        mask[j] |= 1 << i;
        L |= (1 << i) | (1 << j);
      }
    return test(L, 0, 4, crossing ? 2 : 4, crossing ? 2 : 0, 1);
  }
};

int main() {
  z a, b;
  for (int i = 0; i < 289; i++) {
    scanf("%llu%llu", &a, &b);
    V[i] = b + (mask(a) << 64);
    for (auto &j : E[i])
      scanf("%llu", &j);
  }
  int n, m, r, j = 0;
  while (scanf("%d%d%d", &m, &n, &r) == 3) {
    vector<word> A(m), B(n);
    for (auto &q : A)
      for (int k = 0; k < r; ++k)
        scanf("%d", &q.q[k]);
    for (auto &q : B)
      for (int k = 0; k < 9 - r; ++k)
        scanf("%d", &q.q[k]);
    int v = 0, w = 0, z = 0;
    if (r >= 3 && r <= 4) {
      Find L(r, 1, A, B), R(9 - r, 1, B, A);
      v = L.out.size();
      w = R.out.size();
      for (auto l : L.out)
        for (auto p : R.out)
          for (auto a : A)
            for (auto b : B) {
              Pack h;
              h.add(l, r + 1, 0);
              h.add(p, 10 - r, 1);
              h.add(a, r, 3);
              h.add(b, 9 - r, 2);
              if (h.solve(true)) {
                printf("HIT %d\n", j + 1);
                return 1;
              }
            }
    } else if (r == 5 || r == 6) {
      Find Q(r, 2, A, B);
      z = Q.out.size();
      for (auto p : Q.out)
        for (auto b : B)
          for (auto w : B) {
            Pack h;
            h.add(p, r + 2, 0);
            h.add(b, 9 - r, 3);
            h.add(w, 9 - r, 2);
            if (h.solve(false)) {
              printf("HIT DOUBLE %d\n", j + 1);
              return 1;
            }
          }
    }
    printf("%d %d %d %d %d %d\n", ++j, r, nodes, v, w, z);
    fflush(stdout);
  }
}
