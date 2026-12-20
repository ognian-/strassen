// Every projective point of a rational pencil has a primitive integral
// representative, hence at least one modular projective point at each prime.
#include <array>
#include <iostream>
#include <vector>
using namespace std;
using Row = array<int, 13>;
using Image = array<Row, 6>;
int p, inv[50];
int rank_pair(const Image &a, const Image &b) {
  int r = 0, base[13][13] = {};
  for (int i = 0; i < 12; i++) {
    long long v[13];
    for (int j = 0; j < 13; j++)
      v[j] = (i < 6 ? a[i][j] : b[i - 6][j]);
    for (int j = 0; j < 13; j++) {
      int z = v[j] % p;
      if (!z)
        continue;
      if (!base[j][j]) {
        r++;
        for (int h = j; h < 13; h++)
          base[j][h] = p - v[h] % p * inv[z] % p;
        break;
      }
      for (int h = j + 1; h < 13; h++)
        v[h] += base[j][h] * z;
    }
  }
  return r;
}
int main() {
  int n;
  cin >> n;
  vector<Image> raw(2 * n);
  for (auto &m : raw)
    for (auto &r : m)
      for (int &v : r)
        cin >> v;
  while (cin >> p) {
    for (int j = 1; j < p; j++)
      inv[j] = j == 1 ? 1 : p - p / j * inv[p % j] % p;
    vector<vector<Image>> rows(n, vector<Image>(p + 1));
    for (int i = 0; i < n; i++)
      for (int a = 0; a <= p; a++)
        for (int j = 0; j < 6; j++)
          for (int k = 0; k < 13; k++) {
            int u = raw[2 * i][j][k], v = raw[2 * i + 1][j][k];
            rows[i][a][j][k] = ((a == p ? v : u + a * v) % p + p) % p;
          }
    for (int i = 0; i < n; i++)
      for (int k = 0; k < i; k++)
        for (int a = 0; a <= p; a++)
          for (int b = 0; b <= p; b++) {
            auto r = rank_pair(rows[i][a], rows[k][b]);
            if (r < 11)
              cout << p << " " << i << " " << k << " " << a << " " << b << " "
                   << r << "\n";
          }
  }
}
