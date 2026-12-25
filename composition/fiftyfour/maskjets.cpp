// Pairs of masks equal on the raw rows, priced by additional jets.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
struct Edge {
  int x, y, agree;
};
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, cases;
  while (cin >> n >> cases) {
    int N = 1 << n, M = N / 2;
    vector<vector<int>> H(N, vector<int>(n));
    vector<vector<int>> p(n, vector<int>(n));
    map<array<int, 3>, vector<int>> groups;
    vector<Edge> edges;
    for (int i = 0; i < n; ++i) {
      p[i][0] = 1;
      for (int j = 1; j <= i; ++j)
        p[i][j] = p[i - 1][j - 1] + p[i - 1][j];
    }
    for (int m = 0; m < N; ++m) {
      if (m)
        for (int j = 0; j < n; j++)
          H[m][j] = H[m & (m - 1)][j] + p[countr_zero(unsigned(m))][j];
      auto &row = groups[{m & 1, H[m][0], int(popcount(unsigned(m & 0x5555)))}];
      for (int v : row) {
        int z = 0;
        for (int j = 1; j < n; ++j)
          z |= (H[v][j] == H[m][j]) << (j - 1);
        edges.push_back({v, m, z});
      }
      row.push_back(m);
    }
    cout << n << " " << groups.size() << " " << edges.size() << "\n";
    for (int i = 0; i < cases; i++) {
      vector<int> left(N), right(N);
      int option;
      cin >> option;
      for (int &v : left)
        cin >> v;
      if (option)
        for (int &v : right)
          cin >> v;
      vector<int> bad(M, -1);
      int gaps = 0;
      for (int j = 0; j < int(edges.size()); ++j) {
        auto [x, y, z] = edges[j];
        if (option ? bool((left[x] & right[y]) | (left[y] & right[x]))
                   : left[x] != left[y]) {
          if (bad[z] < 0)
            bad[z] = j;
          gaps++;
        }
      }
      for (int b = 1; b < M; b *= 2)
        for (int j = 0; j < M; j++)
          if ((j & b) && bad[j ^ b] < 0)
            bad[j ^ b] = bad[j];
      int first = 0, size = n, mask = 0, num = 0;
      for (int z = 0; z < M; ++z)
        if (bad[z] < 0) {
          int s = popcount(unsigned(z));
          if (s < size) {
            size = s;
            mask = z;
            num = 0;
          }
          if (s == size)
            num++;
        }
      while (bad[(1 << first) - 1] >= 0)
        first++;
      cout << gaps << " " << first << " " << size << " " << mask << " " << num;
      for (int b = 1; b < M; b *= 2)
        if (mask & b) {
          auto [x, y, z] = edges[bad[mask ^ b]];
          assert(!(z & b) && (z & mask) == (mask ^ b));
          cout << " " << x << " " << y;
        }
      cout << "\n";
    }
    assert(cin);
  }
}
