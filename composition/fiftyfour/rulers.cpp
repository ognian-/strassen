// Join path components in strictly increasing order of the new two-gap sum.
// Used to exclude equality on the four exceptional consecutive alphabets.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>

using namespace std;
struct Search {
  static constexpr int limit = 48;
  int r;
  int degree[limit + 1]{}, nb[limit + 1][2]{};
  bool busy[limit * limit + 1]{};
  uint64_t count = 0;

  bool extend(int a, int b, int need, int first) {
    // Prefix sums from the two exposed ends.
    int n1 = 0, n2 = 0, v[limit], w[limit], acc = 0;
    for (int p = a, t = 0; p;) {
      if (p == b)
        return false;
      acc += p;
      v[n1++] = acc;
      int k = nb[p][0] == t ? nb[p][1] : nb[p][0];
      t = p;
      p = k;
    }
    acc = 0;
    for (int p = b, t = 0; p;) {
      acc += p;
      w[n2++] = acc;
      int k = nb[p][0] == t ? nb[p][1] : nb[p][0];
      t = p;
      p = k;
    }
    // A joining edge creates exactly this rectangle of interval sums.
    int st[limit * limit / 4], c = 0;
    bool ok = true;
    for (int i = 0; i < n1 && ok; ++i)
      for (int j = 0; j < n2; ++j) {
        int d = v[i] + w[j];
        if (busy[d]) {
          ok = false;
          break;
        }
        busy[d] = true;
        st[c++] = d;
      }
    if (ok) {
      nb[a][degree[a]++] = b;
      nb[b][degree[b]++] = a;
      if (dfs(need - 1, first))
        return true;
      nb[a][--degree[a]] = 0;
      nb[b][--degree[b]] = 0;
    }
    while (c)
      busy[st[--c]] = false;
    return false;
  }

  bool dfs(int need, int first) {
    ++count;
    if (!need)
      return true;
    // The highest 2*need remaining endpoint values give an upper bound.
    int cap = 2 * need;
    int upper = 0;
    for (int i = r; i >= 1 && cap; --i) {
      int k = min(cap, 2 - degree[i]);
      upper += i * k;
      cap -= k;
    }
    for (int sum = first; sum < 2 * r; ++sum) {
      if (busy[sum])
        continue;
      int lower = 0, left = need;
      for (int i = sum; i < 2 * r && left; ++i)
        if (!busy[i]) {
          lower += i;
          --left;
        }
      if (left || lower > upper)
        break;
      for (int a = sum - r; a + a < sum; ++a) {
        int b = sum - a;
        if (degree[a] < 2 && degree[b] < 2 && extend(a, b, need, sum + 1))
          return true;
      }
    }
    return false;
  }

  void run(int n, int k) {
    assert(n >= 1 && n <= limit && 0 < k && k <= n);
    r = n;
    bool ok = dfs(n - k, n + 1);
    cout << n << " " << k << " " << ok << " " << count;
    if (ok) {
      bool seen[limit + 1]{};
      for (int i = 1; i <= r; ++i)
        if (!seen[i] && degree[i] <= 1) {
          cout << " 0";
          for (int p = i, t = 0; p;) {
            cout << " " << p;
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
