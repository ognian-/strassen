/* Integer facets of one extra degree-nine monomial, using the LIII cone list.
   Floating-point guesses for scaled inverses receive a full integer check. */
#include <assert.h>
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
enum { D = 12, N = 114, CAP = 1 << 21, E = N * (D + 1), LIMIT = 2600 };
static const char name[] = "abdelnprstuy";
struct Facet {
  int w, t[D];
};
struct Set {
  int n, lo[E][D];
  struct Facet F[E];
};
struct Point {
  int x[D], k, extra;
  char s[10];
};
static struct Point all[LIMIT];
static int nall;
static struct Set base;
static int B[N][D], inv[N][D][D], neighbors[N][D];
static int value(int a, int b) { return a > b ? a : b; }
static int pos(int i) {
  return (name[i] == 'p' || name[i] == 's' || name[i] == 't');
}
static int dot(const int *x, const int *t) {
  int q = 0;
  for (int j = 0; j < D; j++)
    q += x[j] * t[j];
  return q;
}
static void prep(struct Set *S) {
  for (int i = 0; i < S->n; i++)
    for (int j = D - 1; j >= 0; j--) {
      int x = S->F[i].t[j];
      S->lo[i][j] = (j == D - 1 || x < S->lo[i][j + 1]) ? x : S->lo[i][j + 1];
    }
}
static void read_int(int *x) {
  int k = scanf("%d", x);
  assert(k == 1);
}
static void initial(void) {
  int V[20][D];
  for (int i = 0; i < 20; i++)
    for (int j = 0; j < D; j++)
      read_int(&V[i][j]);
  base.n = N;
  for (int i = 0; i < N; i++) {
    struct Facet *F = &base.F[i];
    for (int j = 0; j < D; j++)
      read_int(&B[i][j]);
    read_int(&F->w);
    for (int j = 0; j < D; j++)
      read_int(&F->t[j]);
    double A[D][2 * D] = {0};
    for (int j = 0; j < D; j++) {
      for (int k = 0; k < D; k++)
        A[j][k] = V[B[i][j]][k];
      A[j][j + D] = F->w;
    }
    for (int j = 0; j < D; j++) {
      int b = j;
      for (int k = j + 1; k < D; k++)
        if (fabs(A[k][j]) > fabs(A[b][j]))
          b = k;
      for (int k = 0; k < 2 * D; k++) {
        double t = A[b][k];
        A[b][k] = A[j][k];
        A[j][k] = t;
      }
      double t = A[j][j];
      assert(fabs(t) > 1e-8);
      for (int k = 0; k < 2 * D; k++)
        A[j][k] /= t;
      for (int k = 0; k < D; k++)
        if (k != j) {
          double h = A[k][j];
          for (int l = 0; l < 2 * D; l++)
            A[k][l] -= h * A[j][l];
        }
    }
    for (int j = 0; j < D; j++) {
      int total = 0;
      for (int k = 0; k < D; k++) {
        inv[i][j][k] = (int)lround(A[j][k + D]);
        total += inv[i][j][k];
      }
      assert(total == F->t[j]);
    }
    for (int j = 0; j < D; j++)
      for (int k = 0; k < D; k++) {
        int v = 0;
        for (int l = 0; l < D; l++)
          v += V[B[i][j]][l] * inv[i][l][k];
        assert(v == (j == k) * F->w);
      }
  }
  for (int i = 0; i < N; i++)
    for (int j = 0; j < D; j++) {
      int r = -1, p = 0;
      for (int k = 0; k < D; k++)
        if (k != j)
          p |= 1 << B[i][k];
      for (int h = 0; h < N; h++)
        if (h != i) {
          int m = 0;
          for (int k = 0; k < D; k++)
            m |= 1 << B[h][k];
          if (!(p & ~m)) {
            assert(r < 0);
            r = h;
          }
        }
      neighbors[i][j] = r;
    }
  prep(&base);
}
static void place(struct Set *S, const struct Point *v) {
  int d[N];
  S->n = 0;
  for (int i = 0; i < N; i++) {
    struct Facet a = base.F[i];
    d[i] = dot(v->x, a.t) - a.w;
    if (d[i] <= 0)
      S->F[S->n++] = a;
  }
  for (int i = 0; i < N; i++)
    if (d[i] > 0)
      for (int j = 0; j < D; j++) {
        int q = neighbors[i][j];
        if (q >= 0 && d[q] > 0)
          continue;
        int w = 0;
        for (int k = 0; k < D; k++)
          w += v->x[k] * inv[i][k][j];
        assert(w >= 0);
        if (!w)
          continue;
        struct Facet a = base.F[i], *f = &S->F[S->n++];
        f->w = w;
        for (int k = 0; k < D; k++) {
          int64_t h = (int64_t)w * a.t[k] - (int64_t)d[i] * inv[i][k][j];
          assert(h % a.w == 0 && llabs(h / a.w) < 10000000);
          f->t[k] = (int)(h / a.w);
        }
      }
  prep(S);
}
static void list(struct Point v, int l, int rem, int *t) {
  if (!rem) {
    assert(nall < LIMIT);
    all[nall++] = v;
    return;
  }
  int w[N];
  for (int j = l; j < D; j++) {
    int z = 0;
    for (int q = 0; q < base.n; q++) {
      w[q] = t[q] + 2 * base.F[q].t[j];
      z += value(base.F[q].w, w[q] + 2 * (rem - 1) * base.lo[q][j]);
    }
    if (z > CAP)
      continue;
    struct Point p = v;
    p.x[j] += 2;
    p.extra += pos(j);
    p.s[p.k++] = name[j];
    list(p, j, rem - 1, w);
  }
}
static bool okay(const struct Set *s, const struct Point *p) {
  int64_t z = 0;
  for (int i = 0; i < s->n; i++) {
    z += value(s->F[i].w, dot(p->x, s->F[i].t));
    if (z > CAP)
      return false;
  }
  return true;
}
static int gcd(int a, int b) { return b ? gcd(b, a % b) : a; }
static bool move(const struct Point *v, const struct Point *s,
                 const struct Point *q, const struct Set *h) {
  int g = 0;
  for (int k = 0; k < D; k++)
    g = gcd(g, abs(v->x[k] - s->x[k]) / 2);
  struct Point Y = *q;
  for (int m = 1; m <= 9 * g; m++) {
    int deg = 0;
    for (int k = 0; k < D; k++) {
      Y.x[k] += (s->x[k] - v->x[k]) / g;
      if (Y.x[k] < 0)
        return false;
      deg += Y.x[k];
    }
    if (deg < 4)
      return false;
    if (memcmp(Y.x, s->x, sizeof Y.x) && okay(h, &Y))
      return true;
  }
  return false;
}
int main(void) {
  initial();
  for (int k = 2; k <= 9; k++)
    list((struct Point){0}, 0, k, (int[N]){0});
  printf("%d\n", nall);
  char request[20];
  struct Set z;
  for (int i = 0; i < nall; i++)
    if (all[i].k == 9) {
      place(&z, all + i);
      int n = 0, X[LIMIT];
      for (int j = 0; j < nall; j++)
        if (i != j && okay(&z, all + j))
          X[n++] = j;
      printf("scan %s %d", all[i].s, n);
      if (n >= 8 && n <= 11)
        for (int j = 0; j < n; j++)
          printf(" %s", all[X[j]].s);
      puts("");
    }
  while (scanf("%19s", request) == 1) {
    int i = 0;
    while (i < nall && strcmp(request, all[i].s))
      i++;
    assert(i < nall);
    place(&z, all + i);
    int X[LIMIT], n = 0;
    printf("%s", all[i].s);
    for (int j = 0; j < nall; j++)
      if (i != j && okay(&z, all + j))
        X[n++] = j, printf(" %s", all[j].s);
    puts("");
    printf("cross");
    for (int j = 0; j < nall; j++) {
      int t = all[j].k + 2 * all[j].extra;
      if (!all[j].extra || t < 9 || t > 10)
        continue;
      place(&z, all + j);
      unsigned k = 0;
      assert(n < 32);
      for (int r = 0; r < n; r++) {
        if (okay(&z, all + X[r]) || move(all + i, all + j, all + X[r], &z))
          k |= (1u << r);
      }
      printf(" %s=%u", all[j].s, k);
    }
    puts("");
  }
}
