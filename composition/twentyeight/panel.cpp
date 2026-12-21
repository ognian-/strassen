// Count cliques of triples certified by the integral minor test.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
constexpr int N = 248;
using Set = bitset<N>;
using Vec = array<int, 4>;
Set extra[N][N];
Vec rows[N];
int height[N], path[8];
long long nodes[8], total[43];
int best = 44, bestpath[8];

int det(Vec a, Vec b, Vec c, int omit) {
  int i = (omit + 1) % 4, j = (omit + 2) % 4, k = (omit + 3) % 4;
  return a[i] * (b[j] * c[k] - b[k] * c[j]) +
         a[j] * (b[k] * c[i] - b[i] * c[k]) +
         a[k] * (b[i] * c[j] - b[j] * c[i]);
}
bool good(int i, int j, int k) {
  auto a = rows[i], b = rows[j], c = rows[k];
  int g = 0, u[4];
  for (int x = 0; x < 4; x++)
    g = gcd(g, u[x] = det(a, b, c, x));
  if (!g || ((u[0] - u[3]) / g) % 2 == 0)
    return false;
  for (int x = 0; x < 4; x++)
    for (int y = 0; y < x; y++) {
      int t =
          2 * ((a[x] - c[x]) * (b[y] - c[y]) - (a[y] - c[y]) * (b[x] - c[x]));
      if (t % g)
        return true;
    }
  return false;
}
void solve(int d, Set opts, int cost) {
  ++nodes[d];
  if (d == 7) {
    total[cost]++;
    if (cost < best) {
      best = cost;
      copy(path, path + 7, bestpath);
    }
    return;
  }
  int m = opts.count();
  for (size_t x = opts._Find_first(); x < N && m >= 7 - d;
       x = opts._Find_first()) {
    opts[x] = false;
    m--;
    auto more = opts;
    for (int i = 0; i < d; i++)
      more &= extra[path[i]][x];
    path[d] = x;
    if ((int)more.count() >= 6 - d)
      solve(d + 1, more, cost + height[x]);
  }
}
int main() {

  for (int i = 0; i < N; i++) {
    cin >> height[i];
    for (int &v : rows[i])
      cin >> v;
  }
  Set all;
  all.set();
  for (int i = 0; i < N; i++)
    for (int j = i + 1; j < N; j++) {
      for (int k = j + 1; k < N; k++)
        if (good(i, j, k))
          extra[i][j].set(k);
    }
  assert(cin);
  solve(0, all, 0);
  cout << "c";
  for (auto x : nodes)
    cout << " " << x;
  cout << "\n";
  cout << "t";
  for (auto x : total)
    cout << " " << x;
  cout << "\n";
  if (best < 44) {
    cout << "b";
    for (int i = 0; i < 7; i++)
      cout << " " << bestpath[i];
    cout << "\n";
  }
}
