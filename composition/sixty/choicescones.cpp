// Integer certificate on cones of (1,p,d). M marks an unused first flag.
// Upper rows are actual policies, recorded by their maxima at each vertex.
// Lower rows are affine minorants, retaining the winning term at the center.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <vector>
using namespace std;
struct Vec {
  int w, p, d;
  long long operator*(Vec v) const {
    return 1ll * w * v.w + 1ll * p * v.p + 1ll * d * v.d;
  }
  Vec operator+(Vec v) const { return {w + v.w, p + v.p, d + v.d}; }
  Vec operator-(Vec v) const { return {w - v.w, p - v.p, d - v.d}; }
  Vec meet(Vec v) const {
    long long a = 1ll * p * v.d - 1ll * d * v.p,
              b = 1ll * d * v.w - 1ll * w * v.d,
              c = 1ll * w * v.p - 1ll * p * v.w;
    auto g = gcd(gcd(a, b), c);
    if (a < 0 || (!a && (b < 0 || (!b && c < 0))))
      g = -g;
    assert(g && max({abs(a / g), abs(b / g), abs(c / g)}) < 2000000);
    return {int(a / g), int(b / g), int(c / g)};
  }
};
constexpr Vec M = {-100000, 0, 0};
using Poly = vector<Vec>;
const int maxpts = 15;
Poly points;
int N;
using Triple = array<Vec, 3>;
struct Row {
  Triple a[maxpts];
};
using List = vector<Row>;
bool negative(Vec x) { return x.w < -10000; }
bool le(Vec a, Vec b, int i) {
  return negative(a) || (!negative(b) && (a - b) * points[i] <= 0);
}
bool smaller(const Row &a, const Row &b, bool upper) {
  for (int j = 0; j < 3; j++)
    for (int i = 0; i < (upper ? 1 : N); i++)
      if (!le(a.a[upper ? i : 0][j], b.a[upper ? i : 0][j], i))
        return false;
  return true;
}
void add(List &v, const Row &a, bool upper) {
  int i = 0;
  while (i < int(v.size())) {
    if (smaller(v[i], a, upper))
      return;
    if (smaller(a, v[i], upper)) {
      v[i] = v.back();
      v.pop_back();
    } else
      i++;
  }
  v.push_back(a);
}
const int G = 1300;
struct Offer {
  int a;
  vector<pair<int, int>> replies;
};
struct Node {
  int f, b;
  vector<Offer> offers;
} graph[G];
Vec low[30][G];
int m, root, slices, lane;
Vec grids[30];
void load() {
  scanf("%d%d", &m, &root);
  for (int i = 0; i < m; i++) {
    Node &g = graph[i];
    int n;
    scanf("%d%d%d", &g.f, &g.b, &n);
    for (int j = 0; j < n; j++) {
      Offer t;
      int k;
      scanf("%d%d", &t.a, &k);
      while (k--) {
        int u, v;
        scanf("%d%d", &u, &v);
        t.replies.push_back({u, v});
      }
      g.offers.push_back(t);
    }
  }
  scanf("%d", &slices);
  for (int i = 0; i < slices; i++) {
    scanf("%d%d", &grids[i].p, &grids[i].w);
    for (int j = 0; j < m; j++)
      scanf("%d%d", &low[i][j].w, &low[i][j].p);
  }
}
int mode;
bool upper;
List cache[G][5][5];
int turns[G][5][5], turn;
Row face(int a, Vec v) {
  Row r{};
  for (int i = 0; i < (upper ? N : 1); i++) {
    r.a[i] = {v, M, M};
    if (a < 2)
      r.a[i][a + 1] = v;
  }
  return r;
}
int peak;
long long visits;
List &rec(int u, int x, int y) {
  if (mode == 0)
    y = 0;
  if (mode == 1)
    x = 0;
  assert(x <= 4 && y <= 4);
  List &out = cache[u][x][y];
  if (turns[u][x][y] == turn)
    return out;
  turns[u][x][y] = turn;
  out.clear();
  auto &g = graph[u];
  Vec mark = {mode == 4 && y > x, 0, max(x, y - int(mode >= 3))};
  if (g.b >= 0) {
    out.push_back(face(2, mark));
    return out;
  }
  for (auto &o : g.offers) {
    Vec inc = {o.a == 0 ? 9 : o.a == 1 ? 8 : 0, o.a == 2, 0};
    List sets{face(2, {})};
    for (auto [k, t] : o.replies) {
      List one;
      if (t == -2)
        one.push_back(
            face(o.a, low[lane][k] + mark + Vec{o.a == 2 ? 4 : 0, 0, 0}));
      List &active = t == -2 ? one : rec(k, x + (t == 0), y + (t == 1));
      List following;
      for (auto &z : sets)
        for (auto &r : active) {
          Row row{};
          for (int i = 0; i < (upper ? N : 1); i++)
            for (int j = 0; j < 3; j++)
              row.a[i][j] = le(z.a[i][j], r.a[i][j], i) ? r.a[i][j] : z.a[i][j];
          add(following, row, upper);
          ++visits;
        }
      sets.swap(following);
    }
    for (auto &r : sets) {
      for (int i = 0; i < (upper ? N : 1); i++)
        for (auto &v : r.a[i])
          if (!negative(v))
            v = v + inc;
      add(out, r, upper);
    }
  }
  peak = max(peak, int(out.size()));
  return out;
}
List fill(int md, bool U) {
  ++turn;
  mode = md;
  upper = U;
  return rec(root, 0, 0);
}
Poly cut(Poly A, Vec L, bool plus) {
  if (!plus)
    L = Vec{} - L;
  Poly B;
  auto u = A.back();
  for (auto v : A) {
    if ((u * L < 0 && v * L > 0) || (u * L > 0 && v * L < 0))
      B.push_back(L.meet(u.meet(v)));
    if (v * L >= 0)
      B.push_back(v);
    u = v;
  }
  return B;
}
bool ok(const Triple &z, const List &f, Vec amount, Vec &line) {
  bool here = false;
  for (auto &r : f) {
    bool pass = true;
    for (int i = 0; i < N; i++)
      for (int j = 0; j < 3; j++) {
        auto a = r.a[i][j], b = z[j];
        if (negative(a))
          continue;
        Vec slope = a - b - amount;
        if (negative(b) || slope * points[i] > 0) {
          pass = false;
          if (!i)
            goto step;
          line = slope;
        }
      }
    if (pass)
      return true;
    here = true;
  step:;
  }
  if (!here)
    line = M;
  return false;
}
int cells, task, deep;
void prove(Poly A, int depth = 0) {
  deep = max(deep, depth);
  assert(A.size() >= 3);
  points = A;
  Vec center = {};
  for (auto v : points)
    center = center + v;
  points.insert(points.begin(), center);
  N = int(points.size());
  assert(N <= maxpts);
  if (++cells % 100 == 0)
    fprintf(stderr, "cells %d depth %d runs %lld\n", cells, depth, visits);
  if (depth > 54 || cells >= 1800)
    exit(21);

  auto branch = [&](Vec line, int j, Triple z) {
    if (negative(line)) {
      printf("failed %d at %d %d %d. costs", j, center.w, center.p, center.d);
      for (auto v : z)
        printf(" %lld", v * center);
      printf("\n");
      exit(0);
    }
    assert(*max_element(A.begin(), A.end(),
                        [&](Vec x, Vec y) { return x * line < y * line; }) *
               line >
           0);
    assert(center * line <= 0);
    printf("cut %d %d %d %d %d\n", lane, depth, line.w, line.p, line.d);
    prove(cut(A, line, true), depth + 1);
    prove(cut(A, line, false), depth + 1);
  };
  Vec line;
  if (task == 3) {
    Vec E = {8, -1, 1}; // e minus one
    Vec H = E * center >= 8 * center.w ? Vec{8, 0, 0} : E;
    auto B = fill(4, true);
    auto X = fill(0, false), Y = fill(1, false);
    for (auto &x : X)
      for (auto &y : Y) {
        Triple z;
        for (int i = 0; i < 3; i++) {
          auto a = x.a[0][i], b = y.a[0][i];
          if (!negative(a))
            a = a - H;
          if (!negative(b))
            b = b - E;
          z[i] = le(a, b, 0) ? b : a;
        }
        if (!ok(z, B, {10, 0, 0}, line)) {
          branch(line, 3, z);
          return;
        }
      }
    return;
  }
  auto B = fill(2, true);
  auto C = task == 2 ? fill(3, true) : List{};
  for (int j = 0; j <= (task == 0); j++) {
    List H = fill(j, false);
    for (auto &r : H) {
      auto z = r.a[0];
      if (ok(z, B, {task ? 8 : 10, 0, 0}, line))
        continue;
      if (task == 2) {
        Vec earlier = line;
        Vec backup = M;
        bool success = true;

        auto check = [&](bool state) {
          if (!state) {
            if (success || !negative(line))
              backup = line;
            success = false;
          }
        };
        check(ok(z, C, {}, line));

        check(ok(z, B, {-47, 6, -3}, line)); // 28-3x
        List W{face(2, {})};
        for (int i = 0; i < N; i++)
          W[0].a[i] = {Vec{}, Vec{110, 0, 0}, Vec{109, 0, 0}};
        check(ok(z, W, {}, line));
        if (success)
          continue;
        line = !negative(earlier) ? earlier : backup;
      }
      branch(line, j, z);
      return;
    }
  }
}
int main(int argc, char **argv) {
  load();
  assert(argc >= 2);
  task = atoi(argv[1]);
  if (task == 0) {
    for (lane = argc > 2 ? atoi(argv[2]) : 0;
         lane < (argc > 3 ? atoi(argv[3]) : slices - 1); lane++) {
      auto a = grids[lane], b = grids[lane + 1];
      prove({{4 * a.w, 4 * a.p, 9 * a.w},
             {4 * b.w, 4 * b.p, 9 * b.w},
             {0, 0, 1}});
      printf("slice %d %d %d %d %lld\n", lane, cells, deep, peak, visits);
      fflush(stdout);
    }
  } else {
    lane = slices - 1;
    if (task == 1)
      prove({{1, 17, 0}, {1, 17, 8}, {0, 1, 1}, {0, 1, 0}});
    if (task == 2)
      prove({{1, 17, 9}, {0, 1, 2}, {0, 0, 1}});
    if (task == 3) {
      prove({{1, 17, 14}, {1, 17, 17}, {0, 1, 1}});
      prove({{1, 17, 17}, {0, 1, 1}, {0, 1, 2}});
    }
    printf("case %d %d %d %d %lld\n", task, cells, deep, peak, visits);
    fflush(stdout);
  }
}
