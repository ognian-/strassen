
#include <bit>
#include <iostream>
#include <vector>
using namespace std;
using U = unsigned long long;
int main() {
  int n, m, k;
  cin >> n >> m >> k;
  int p[64];
  for (int i = 0; i < n; ++i)
    cin >> p[i];
  vector<U> cuts(m), ban(k);
  for (U &x : cuts)
    cin >> x;
  for (U &x : ban)
    cin >> x;
  U winner = 0, nodes = 0;
  int best = -1;
  auto visit = [&](auto &&rec, int i, int left, int price, U s) -> void {
    ++nodes;
    if (left > i || price + left * (i ? p[i - 1] : 0) <= best)
      return;
    if (!left) {
      for (U x : cuts)
        if (popcount(x & s) < 3)
          return;
      for (U x : ban)
        if ((x & s) == x)
          return;
      winner = s;
      best = price;
      return;
    }
    for (int j = i - 1; j >= left - 1; j--)
      rec(rec, j, left - 1, price + p[j], s | (1ULL << j));
  };
  visit(visit, n, 10, 0, 0);
  cout << best << " " << nodes << " " << winner << "\n";
}
