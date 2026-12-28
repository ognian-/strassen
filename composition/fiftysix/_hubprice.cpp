#include <cstdint>
#include <iostream>
using namespace std;
using u = __uint128_t;
struct obs {
  int a, b, z[4][12];
  void read() {
    cin >> a >> b;
    for (auto &r : z)
      for (int i = 0; i < a; i++)
        cin >> r[i];
  }
  int score(int m, int A[10][10]) {
    u D[120] = {};
    int total = 0;
    for (int i = 0; i < m; i++)
      for (int k = 0; k < a; k++) {
        u x = 0;
        for (int j = 0; j < m; j++)
          for (int l = 0; l < 4; l++)
            if (A[i][j] >> l & 1)
              x ^= u(z[l][k]) << (j * b);
        while (x) {
          int p = ((uint64_t)x) ? __builtin_ctzll((uint64_t)x)
                                : 64 + __builtin_ctzll(uint64_t(x >> 64));
          if (D[p])
            x ^= D[p];
          else {
            total++;
            D[p] = x;
            break;
          }
        }
      }
    return total;
  }
};
int main() {
  obs L[9][3];
  for (auto &row : L)
    for (auto &t : row)
      t.read();
  int n, m;
  while (cin >> n >> m) {
    int P[5][5][4] = {};
    for (int k = 0; k < m; k++) {
      int i, j, h;
      cin >> i >> j >> h;
      P[i][j][h / 4] ^= 1 << (h % 4);
    }
    for (int rev = 0; rev < 2; rev++)
      for (int b = 0; b < 4; b++) {
        int A[10][10] = {};
        auto g = [=](int l) { return (rev ? (l / 2 + (l % 2) * 2) : l) ^ b; };
        for (int i = 0; i < n; i++)
          for (int j = 0; j < n; j++)
            for (int k = 0; k < 4; k++) {
              int &z =
                  A[2 * (rev ? j : i) + g(k) / 2][2 * (rev ? i : j) + g(k) % 2];
              if (i == j)
                z = 1 << g(k);
              for (int l = 0; l < 4; l++)
                if (P[i][j][k] >> l & 1)
                  z ^= 1 << g(l);
            }
        for (auto &row : L)
          cout << row[0].score(2 * n, A) + row[1].score(2 * n, A) -
                      row[2].score(2 * n, A)
               << " ";
      }
    cout << "\n";
  }
}
