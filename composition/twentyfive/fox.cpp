// Distinct planes have separate projective parameters. The expected rank
// is eleven when the two factors are independent and six otherwise.
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Row = array<int, 13>;
using Image = array<Row, 6>;
int main() {
  int p;
  while (cin >> p) {
    array<vector<Image>, 3> table;
    for (auto &plane : table) {
      Image basis[3];
      for (auto &H : basis)
        for (auto &u : H)
          for (auto &a : u)
            cin >> a;
      auto add = [&](int a, int b, int c) {
        Image A = {};
        for (int r = 0; r < 6; r++)
          for (int j = 0; j < 13; j++)
            A[r][j] =
                (a * basis[0][r][j] + b * basis[1][r][j] + c * basis[2][r][j]) %
                p;
        plane.push_back(A);
      };
      for (int a = 0; a < p; a++)
        for (int b = 0; b < p; b++)
          add(1, a, b);
      for (int b = 0; b < p; b++)
        add(0, 1, b);
      add(0, 0, 1);
    }
    int inv[64] = {};
    for (int i = 1; i < p; i++)
      for (int j = 1; j < p; j++)
        if (i * j % p == 1)
          inv[i] = j;
    for (int i = 0; i < 3; i++)
      for (int j = i + 1; j < 3; j++) {
        int m = p * p + p + 1;
        long long drops = 0;
        for (int a = 0; a < m; a++)
          for (int b = 0; b < m; b++) {
            Row mat[12];
            for (int r = 0; r < 6; r++)
              mat[r] = table[i][a][r], mat[r + 6] = table[j][b][r];
            int h = 0;
            for (int c = 0; c < 13; c++) {
              int r = h;
              while (r < 12 && !mat[r][c])
                r++;
              if (r == 12)
                continue;
              if (r != h)
                swap(mat[h], mat[r]);
              int s = inv[mat[h][c]];
              for (int k = h + 1; k < 12; k++)
                if (mat[k][c]) {
                  int t = p - (mat[k][c] * s) % p;
                  for (int l = c + 1; l < 13; l++)
                    mat[k][l] = (mat[k][l] + t * mat[h][l]) % p;
                }
              h++;
            }
            assert(h <= 11);
            if (h < 11) {
              drops++;
              cout << p << " " << i << " " << j << " " << a << " " << b << " "
                   << h << "\n";
            }
          }
        cout << p << " " << i << " " << j << " -1 " << m * m << " " << drops
             << "\n";
      }
  }
}
