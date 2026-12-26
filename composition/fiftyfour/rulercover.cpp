#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>

using namespace std;
struct Search {
  static constexpr int maxn = 48;
  int r, h;
  int deg[maxn + 1]{}, nb[maxn + 1][2]{}, want[maxn + 1]{};
  bool busy[maxn * maxn + 1]{};
  uint64_t nodes = 0, labels = 0, degrees = 0;
  static uint64_t bit(int a) { return uint64_t(1) << a; }

  bool add(int a, int b, uint64_t sums) {
    // Prefix sums from either exposed end. The two paths must differ.
    int v[maxn], w[maxn], u = 0, t = 0, cost = 0;
    for (int p = a, last = 0; p;) {
      if (p == b)
        return false;
      v[u++] = (cost += p);
      int y = nb[p][0] == last ? nb[p][1] : nb[p][0];
      last = p;
      p = y;
    }
    cost = 0;
    for (int p = b, last = 0; p;) {
      w[t++] = (cost += p);
      int y = nb[p][0] == last ? nb[p][1] : nb[p][0];
      last = p;
      p = y;
    }
    // a+b is pre-booked. Reserve all new intervals of length >=3.
    bool ok = true;
    int st[maxn * maxn / 4], j = 0;
    for (int x = 0; x < u && ok; ++x)
      for (int y = (x == 0); y < t; ++y) {
        int d = v[x] + w[y];
        if (busy[d]) {
          ok = false;
          break;
        }
        busy[d] = true;
        st[j++] = d;
      }
    if (ok) {
      nb[a][deg[a]++] = b;
      nb[b][deg[b]++] = a;
      if (join(sums ^ bit(a + b - r)))
        return true;
      nb[a][--deg[a]] = 0;
      nb[b][--deg[b]] = 0;
    }
    while (j)
      busy[st[--j]] = false;
    return false;
  }

  bool join(uint64_t sums) {
    ++nodes;
    if (!sums)
      return true;
    uint64_t live = 0, reversed = 0;
    for (int i = 1; i <= r; ++i)
      if (deg[i] < want[i]) {
        live |= bit(i);
        reversed |= bit(r - i);
      }
    int best = maxn, first = -1;
    uint64_t choices = 0;
    // Force each colour (edge sum) once.
    for (uint64_t u = sums; u; u &= u - 1) {
      int j = countr_zero(u);
      uint64_t z = (reversed << j) & live & (bit((j + r + 1) / 2) - 1);
      if (!z)
        return false;
      if (popcount(z) < best) {
        best = popcount(z);
        first = j + r;
        choices = z;
      }
    }
    // A vertex with two units still due needs two different neighbours.
    for (uint64_t u = live; u; u &= u - 1) {
      int i = countr_zero(u);
      uint64_t z = ((sums << (r - i)) & live) & ~bit(i);
      int slack = popcount(z) - want[i] + deg[i];
      if (slack < 0)
        return false;
      if (slack == 0) {
        return add(i, countr_zero(z), sums);
      }
      if (want[i] - deg[i] == 1 && slack + 1 < best) {
        best = slack + 1;
        first = -i;
        choices = z;
      }
    }
    for (uint64_t z = choices; z; z &= z - 1) {
      int i = countr_zero(z);
      if (add(i, first > 0 ? first - i : -first, sums))
        return true;
    }
    return false;
  }

  bool colours(int left, int start, int total, uint64_t sums) {
    if (left == 0) {
      if (total != 0)
        return false;
      ++labels;
      return join(sums);
    }
    if (total < left * start + left * (left - 1) / 2 ||
        total > left * (2 * r - 1) - left * (left - 1) / 2)
      return false;
    for (int i = start; i <= 2 * r - left; ++i) {
      if (left * i + left * (left - 1) / 2 > total)
        break;
      busy[i] = true;
      if (colours(left - 1, i + 1, total - i, sums | bit(i - r)))
        return true;
      busy[i] = false;
    }
    return false;
  }

  bool endpoints(int v, int left, int total, int ends) {
    int q = left / 2;
    int hi = q * (2 * v - q + 1) + (left % 2) * (v - q);
    if (left > v * 2 || total + hi < h * r + h * (h + 1) / 2)
      return false;
    if (!v) {
      if (!ends && h)
        return false;
      ++degrees;
      return colours(h, r + 1, total, 0);
    }
    for (int i = min(left, 2); i >= 0; --i) {
      want[v] = i;
      if (endpoints(v - 1, left - i, total + v * i, ends + (i == 1)))
        return true;
    }
    return false;
  }
  void run(int n, int k) {
    assert(n >= 1 && n <= maxn && 0 < k && k <= n);
    r = n;
    h = n - k;
    bool ok = endpoints(r, h * 2, 0, 0);
    cout << n << " " << k << " " << ok << " " << degrees << " " << labels << " "
         << nodes << " ";
    if (ok) {
      bool seen[maxn + 1]{};
      for (int i = 1; i <= r; ++i)
        if (!seen[i] && deg[i] <= 1) {
          cout << 0 << " ";
          for (int p = i, t = 0; p;) {
            cout << p << " ";
            seen[p] = true;
            int y = nb[p][0] == t ? nb[p][1] : nb[p][0];
            t = p;
            p = y;
          }
        }
      for (int i = 1; i <= r; ++i)
        assert(seen[i]);
    }
    cout << endl;
  }
};
int main() {
  int n, k;
  while (cin >> n >> k) {
    Search s;
    s.run(n, k);
  }
}
