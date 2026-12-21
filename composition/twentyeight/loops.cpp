#include <array>
#include <cstdio>
#include <vector>
using namespace std;
int main() {
  int n;
  scanf("%d", &n);
  vector<array<int, 18>> t(n);
  for (auto &u : t)
    for (int &x : u)
      scanf("%d", &x);
  for (auto &a : t)
    for (auto &b : t) {
      int v = 0, total = 0;
      for (int i = 0; i < 18; i += 2)
        if (!(v >> i & 1)) {
          ++total;
          int h = i;
          do {
            v |= 1 << h;
            h = b[a[h]];
          } while (h != i);
        }
      putchar(total);
    }
}
