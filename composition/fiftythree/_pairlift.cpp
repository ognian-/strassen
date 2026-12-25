// Necessary homogeneous equations for a three-pair reading. Use the
// fraction-free engine on degree two in six nonzero variables.
#define PAIR_LIFT
#define WIDTH 21
#include "moments.cpp"

int x[16][6];
int idx[6][6];
using Vec = array<RInt, 6>;
Row mult(Vec u, Vec v) {
  Row w = {};
  for (int i = 0; i < 6; i++)
    if (u[i])
      for (int j = 0; j < 6; j++)
        if (v[j])
          w[idx[i][j]] += u[i] * v[j];
  return w;
}
template <size_t M>
array<RInt, M> operator-(array<RInt, M> a, array<RInt, M> b) {
  for (int i = 0; i < M; i++)
    a[i] -= b[i];
  return a;
}
Vec unit(int i) {
  Vec w = {};
  w[i] = 1;
  return w;
}
bool gone(Space &A) {
  for (int j = 0; j < 21; j++)
    if (A.zero(j))
      return true;
  return false;
}
Vec f[16][3];
bool vanish(const Space &A, Vec u) { return A.span(mult(u, unit(0))); }
void insert(Space &A, Vec u) {
  for (int i = 0; i < 6; i++)
    A.add(mult(u, unit(i)));
}
int edges[8];
int saturate(Space &A) {
  int prev = -1;
  while (A.rank > prev) {
    prev = A.rank;
    for (auto h : edges) {
      int a = h / 16, b = h % 16;
      int count = 0;
      for (int j = 0; j < 3; j++) {
        int k = (j + 1) % 3;
        Row d = mult(f[a][j], f[b][k]) - mult(f[b][j], f[a][k]);
        if (A.span(d) || vanish(A, f[a][j] - f[a][k]) ||
            vanish(A, f[b][j] - f[b][k])) {
          count++;
          insert(A, f[a][j] - f[a][k]);
          if (gone(A))
            return 2;
          insert(A, f[b][j] - f[b][k]);
          if (gone(A))
            return 2;
        }
      }
      if (count >= 2)
        return 1;
    }
    if (gone(A))
      return 2;
    for (int v = 0; v < 6; v++) {
      // A linear combination supported on x_v times a linear form implies that
      // form.
      Space T;
      int order[21], N = 0;
      for (int j = 0; j < 21; j++) {
        bool last = false;
        for (int i = 0; i < 6; i++)
          last |= (j == idx[v][i]);
        if (!last)
          order[N++] = j;
      }
      for (int i = 0; i < 6; i++)
        order[N++] = idx[v][i];
      for (auto &r : A.a) {
        Row w;
        for (int j = 0; j < 21; j++)
          w[j] = r[order[j]];
        T.add(w);
      }
      for (int j = 15; j < 21; j++)
        if (T.a[j][j]) {
          Vec u;
          copy(T.a[j].begin() + 15, T.a[j].end(), u.begin());
          insert(A, u);
          if (gone(A))
            return 3;
        }
      if (gone(A))
        return 3;
    }
  }
  return 0;
}
int main() {
  int k = 0;
  for (int i = 0; i < 6; i++)
    for (int j = i; j < 6; j++)
      idx[i][j] = idx[j][i] = k++;
  int n;
  while (cin >> n) {
    for (int j = 0; j < 16; j++)
      for (int i = 0; i < 6; i++) {
        cin >> x[j][i];
        f[j][i / 2][i] = x[j][i];
      }
    for (int z = 0; z < n; z++) {
      Space A;
      for (int &t : edges) {
        cin >> t;
        int a = t / 16, b = t % 16;
        A.add(mult(f[a][0] - f[a][1], f[b][0] - f[b][2]) -
              mult(f[b][0] - f[b][1], f[a][0] - f[a][2]));
      }
      int r = gone(A) ? 2 : saturate(A);
      cout << r << " " << A.rank;
      if (!r) {
        for (int i = 0; i < 21; i++)
          if (A.a[i][i]) {
            for (int j = 0; j < 21; j++) {
              assert(abs(A.a[i][j]) < (1LL << 62));
              cout << " " << (long long)A.a[i][j];
            }
          }
      }
      cout << "\n";
    }
  }
}
