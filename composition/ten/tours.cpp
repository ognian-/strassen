// Prescribed-edge one-trees with integer potentials, priced in eighths.
#include <algorithm>
#include <array>
#include <iostream>
using Vec = std::array<int, 17>;
int n;
Vec m[17];

int cost(int r, int j, const Vec &g, Vec &degree) {
  int value = 0;
  auto edge = [&](int a, int b) { return 8 * m[a][b] + g[a] + g[b]; };
  auto add = [&](int a, int b) {
    degree[a]++;
    degree[b]++;
    value += edge(a, b);
  };
  int k = -1;
  for (int i = 0; i < n; i++) {
    value -= 2 * g[i];
    if (i != r && i != j && (k < 0 || edge(r, i) < edge(r, k)))
      k = i;
  }
  add(r, j);
  add(r, k);
  Vec parent{}, best{};
  parent.fill(-1);
  best.fill(100000);
  int x = j;
  for (int h = 0; h < n - 2; h++) {
    best[x] = -100000;
    int a = -1;
    for (int i = 0; i < n; i++)
      if (i != r && best[i] != -100000) {
        if (int v = edge(x, i); v < best[i]) {
          parent[i] = x;
          best[i] = v;
        }
        if (a < 0 || best[i] < best[a])
          a = i;
      }
    add(a, parent[a]);
    x = a;
  }
  return value;
}
int main() {
  int goal;
  while (std::cin >> n >> goal) {
    for (int i = 0; i < n; i++)
      for (int j = 0; j < n; j++)
        std::cin >> m[i][j];
    int best = -1, a = 0, b = 0;
    Vec proof{};
    for (int r = 0; r < n && best <= 16 * goal; r++) {
      Vec order;
      for (int j = 0; j < n; j++)
        order[j] = j;
      std::sort(order.begin(), order.begin() + n, [&](int i, int j) {
        return m[r][i] > m[r][j] || (m[r][i] == m[r][j] && i < j);
      });
      for (int p = 0; p < n - 1 && best <= 16 * goal; p++) {
        int j = order[p];
        Vec g{};
        for (int iter = 0; iter < 16; iter++) {
          Vec degree{};
          int val = cost(r, j, g, degree);
          if (val > best) {
            best = val;
            a = r;
            b = j;
            proof = g;
          }
          if (best > 16 * goal)
            break;
          bool optimal = true;
          for (int i = 0; i < n; i++) {
            g[i] += (degree[i] - 2) * (iter < 6 ? 2 : 1);
            if (degree[i] != 2)
              optimal = false;
          }
          if (optimal)
            break;
        }
      }
    }
    std::cout << best << " " << a << " " << b;
    for (int i = 0; i < n; i++)
      std::cout << " " << proof[i];
    std::cout << "\n";
  }
}
