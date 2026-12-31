// Necessary tests over Q for any selected pure pairs in a sum-sixteen
// placement.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <string>
using namespace std;

using Word = array<int, 10>;
struct Merge {
  int p[24];
  Merge() {
    for (int i = 0; i < 24; i++)
      p[i] = i;
  }
  int get(int i) { return p[i] == i ? i : p[i] = get(p[i]); }
  void join(int i, int j) { p[get(i)] = get(j); }
};
struct Mat {
  int a, b, c, d;
  int det() const { return a * d - b * c; }
  Mat operator*(Mat m) const {
    return {a * m.a + b * m.c, a * m.b + b * m.d, c * m.a + d * m.c,
            c * m.b + d * m.d};
  }
  Mat operator*(int m) const { return {a * m, b * m, c * m, d * m}; }
  Mat tr() const { return {a, c, b, d}; }
  bool operator==(const Mat &) const = default;
  int flip() const { return a ? 1 : -1; }
};

struct Edge {
  int i, j, k;
  Mat O;
};
int parity(int x, int y) { return popcount(unsigned(x & y)) % 2; }
int sign(int x, int y) { return 1 - 2 * parity(x, y); }

struct Test {
  int n, h;
  Word x{}, y{}, dx{};
  Mat T[10][10]{};
  Merge I, C, D;
  bool full(int i, int j) const { return parity(dx[i], dx[j]); }
  bool across(int i, int j) const { return (i < n) != (j < n); }
  int test(const Word &w) {
    for (int i = 0; i < h; i++) {
      x[i] = w[i] >> 4;
      y[i] = w[i] & 15;
      dx[i] = x[i] ^ y[i];
    }
    for (int i = 0; i < n; i++)
      for (int j = n; j < h; j++)
        if (full(i, j))
          I.join(i, j);
    for (int i = 0; i < n; i++)
      for (int j = n; j < h; j++)
        if (!full(i, j)) {
          int p = 2 * i + parity(dx[i], x[j]), q = 2 * j + parity(x[i], dx[j]);
          D.join(p, q);
          if (I.get(i) == I.get(j)) {
            C.join(i, j);
            D.join(p ^ 1, q ^ 1);
          }
        }
    for (int i = 0; i < n; i++)
      for (int j = n; j < h; j++)
        if (full(i, j) && C.get(i) == C.get(j))
          return 0;
    for (int i = 0; i < h; i++) {
      if (D.get(2 * i) == D.get(2 * i + 1))
        return 1;
      for (int j = 0; j < i; j++) {
        int r = D.get(2 * i), s = D.get(2 * i + 1), t = D.get(2 * j),
            u = D.get(2 * j + 1);
        if (!across(i, j)) {
          if (dx[i] == dx[j] && r == t && s == u)
            return 2;
        } else if (full(i, j) && ((r == t && s == u) || (r == u && s == t)))
          return 3;
      }
    }
    int early = angular(false);
    if (early != 9)
      return early;
    int late = angular(true);
    return late == 9 ? 15 : late + 5;
  }
  int angular(bool repeated) {
    Word signs{};
    for (int v = 0; v < h; v++)
      if (!signs[v]) {
        signs[v] = 1;
        for (int k = 0; k < h; k++)
          for (int i = 0; i < h; i++)
            if (signs[i])
              for (int j = 0; j < h; j++)
                if (across(i, j) && full(i, j)) {
                  int e = signs[i] * sign(x[i], x[j]) * sign(y[i], y[j]);
                  if (signs[j] && signs[j] != e)
                    return 4;
                  signs[j] = e;
                }
      }
    for (int i = 0; i < h; i++)
      if (signs[i] < 0)
        swap(x[i], y[i]);
    array<Edge, 256> L;
    int l = 0;
    for (int i = 0; i < n; i++)
      for (int j = n; j < h; j++) {
        Mat a{sign(x[i], x[j]), sign(x[i], y[j]), sign(y[i], x[j]),
              sign(y[i], y[j])};
        T[i][j] = a;
        T[j][i] = a.tr();
        if (full(i, j)) {
          assert(a.det() == 2);
          continue;
        }
        if (I.get(i) != I.get(j))
          continue;
        Mat O = a.b == a.c ? Mat{a.a, 0, 0, -a.a} : Mat{0, a.b, a.b, 0};
        L[l++] = {i, j, 0, O};
      }
    if (repeated) {
      // A repeated direction gives two independent equations on each
      // common opposite reading. Equal signs give a quarter-turn link.
      for (int i = 0; i < h; i++)
        for (int k = 0; k < i; k++)
          if (!across(i, k) && dx[i] == dx[k]) {
            int first[2] = {-1, -1};
            for (int j = 0; j < h; j++)
              if (across(i, j) && full(i, j)) {
                Mat A = T[i][j], B = T[k][j];
                assert(A == B || A == B * (-1));
                int &v = first[A == B];
                if (v < 0)
                  v = j;
                else {
                  Mat Z = A.tr() * T[i][v];
                  Mat O{Z.a / 2, Z.b / 2, Z.c / 2, Z.d / 2};
                  assert(O.det() == 1 && l < 256);
                  L[l++] = {v, j, 2, O};
                }
              }
          }
    }
    for (int step = 0; step < h; step++) {
      int tag[10], ex[10] = {};
      Mat R[10];
      fill(tag, tag + h, -1);
      for (int r = 0; r < h; r++)
        if (tag[r] < 0) {
          tag[r] = r;
          R[r] = Mat{1, 0, 0, 1};
          // v -> O v / (x^2-y^2) or O v / (x^2+y^2).
          for (int k = 0; k < h; k++) {
            bool change = false;
            for (int z = 0; z < l; z++) {
              auto [i, j, t, a] = L[z];
              if (tag[i] != r && tag[j] != r)
                continue;
              if (tag[i] != r) {
                swap(i, j);
                a = a.tr() * (t ? 1 : a.flip());
              }
              int u = t == 2 ? ex[i] : -ex[i] - t;
              Mat b = (a * R[i]) * (t ? 1 : R[i].flip());
              if (tag[j] < 0) {
                tag[j] = r;
                R[j] = b;
                ex[j] = u;
                change = true;
              } else if (tag[j] != r || ex[j] != u || R[j] != b)
                return 5;
            }
            if (!change)
              break;
          }
        }
      for (int i = 0; i < n; i++)
        for (int j = n; j < h; j++)
          if (tag[i] == tag[j]) {
            Mat A = R[i].tr() * T[i][j] * R[j];
            if (A.b != -A.c || A.a != 1 || A.d != (full(i, j) ? 1 : -1) ||
                ex[i] + ex[j] != -int(full(i, j)))
              return 6;
          }
      bool added = false;
      for (int i = 0; i < h && !added; i++)
        for (int k = 0; k < i && !added; k++)
          if (!across(i, k) && tag[i] == tag[k] && ex[i] == ex[k]) {
            Mat W = R[i] * R[k].tr();
            assert(W.det() == 1);
            if (dx[i] == dx[k] && W.a)
              return 7;
            for (int j = 0; j < h; j++)
              if (across(i, j) && tag[i] != tag[j] && full(i, j) &&
                  full(k, j)) {
                Mat A = T[i][j], B = W * T[k][j];
                if (A == B)
                  continue;
                if (A == B * (-1))
                  return 8;
                Mat O{(A.a + B.a) / 2, (A.c + B.c) / 2, (A.b + B.b) / 2,
                      (A.d + B.d) / 2};
                assert(O.det() == 1 && l < 256);
                L[l++] = {i, j, 1, O};
                added = true;
                break;
              }
          }
      if (!added) {
#ifdef SHOW_COMPONENTS
        if (repeated)
          for (int i = 0; i < h; i++) {
            Mat a = R[i];
            cout << x[i] * 16 + y[i] << " " << I.get(i) << " " << tag[i]
                 << " " << ex[i] << " " << a.a << " " << a.b << " " << a.c
                 << " " << a.d << " ";
          }
#endif
        return 9;
      }
    }
    assert(false);
    return -1;
  }
};

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n = 5, k;
  string m;
  Word w{};
  while (cin >> m) {
    if (m == "profile")
      n--;
    if (m != "trace") {
      getline(cin, m);
      continue;
    }
    cin >> k;
    for (int i = 0; i < 8; i++)
      cin >> w[i];
    int p = Test{n, 8}.test(w);
    cout << n << " " << k << " " << p << "\n";
  }
}
