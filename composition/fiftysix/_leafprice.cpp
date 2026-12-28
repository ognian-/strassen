#include <algorithm>
#include <array>
#include <bit>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
struct sub {
  int n = 0, V[24] = {};
  void push(int v) {
    while (v) {
      int k = countr_zero((unsigned)v);
      if (V[k])
        v ^= V[k];
      else {
        V[k] = v;
        n++;
        break;
      }
    }
  }
  void merge(const sub &s) {
    for (int v : s.V)
      if (v)
        push(v);
  }
};
struct cell {
  sub A, B;
  int M[24] = {};
  void merge(const cell &s, int d) {
    for (int i = 0; i < d; i++)
      M[i] ^= s.M[i];
    A.merge(s.A);
    B.merge(s.B);
  }
  int saving(int d) const {
    auto K = A;
    int R[24], T[24];
    copy(B.V, B.V + d, T);
    for (int i = d - 1; i >= 0; i--)
      if (T[i])
        for (int j = 0; j < i; j++)
          if (T[j] >> i & 1)
            T[j] ^= T[i];
    for (int i = 0; i < d; i++) {
      int z = M[i] ^ (1 << i);
      if (T[i])
        R[i] = z;
      else {
        for (int j = 0; j < i; j++)
          if ((T[j] >> i) & 1)
            z ^= R[j];
        K.push(z);
      }
    }
    return d - B.n - K.n;
  }
};
using query = array<cell, 3>;
struct judge {
  int d = 24;
  vector<query> D;
  vector<query> H[4];
  int saving(int a, int b, int c, int g) {
    int z = 0;
    for (int i = 0; i < 3; i++) {
      cell t = D[0][i];
      t.merge(H[0][a][i], d);
      t.merge(H[1][b][i], d);
      t.merge(H[2][c][i], d);
      t.merge(H[3][g][i], d);
      z += (i == 2 ? -1 : 1) * t.saving(d);
    }
    return z;
  }
};
int main() {
  judge T;
  int n;
  cin >> n;
  T.D.resize(n);
  for (auto &q : T.D)
    for (auto &c : q) {
      int na, nb, x;
      cin >> na >> nb;
      while (na--) {
        cin >> x;
        c.A.push(x);
      }
      while (nb--) {
        cin >> x;
        c.B.push(x);
      }
      for (int i = 0; i < T.d; i++)
        cin >> c.M[i];
    }
  for (auto &w : T.H) {
    int l;
    cin >> l;
    w.resize(l);
    for (auto &q : w) {
      int s;
      cin >> s;
      while (s--) {
        int id;
        cin >> id;
        for (int i = 0; i < 3; i++)
          q[i].merge(T.D[id][i], T.d);
      }
    }
  }
  map<int, int> C;
  auto &H = T.H;
  for (int a = 0; a < H[0].size(); a++)
    for (int b = 0; b < H[1].size(); b++)
      for (int c = 0; c < H[2].size(); c++)
        for (int g = 0; g < H[3].size(); g++)
          ++C[T.saving(a, b, c, g)];
  for (auto [k, v] : C)
    cout << k << " " << v << "\n";
}
