#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using B = uint64_t;
// For each previous row, test all 256 or 512 new rows simultaneously.
// The adjacency mask keeps descending order within tied positions.
struct masks {
  B adj[512][8]{}, avoid[512][10][8]{}, cover[512][8]{};
  masks() {
    for (int u = 0; u < 512; u++)
      for (int s = 0; s < 512; s++) {
        B v = B(1) << (s & 63);
        if (!(s & u & ~(s << 1))) adj[u][s >> 6] |= v;
        if ((s & u) == u) cover[u][s >> 6] |= v;
        for (int i = popcount(unsigned(s ^ u)); i >= 0; i--)
          avoid[u][i][s >> 6] |= v;
      }
  }
} all;
struct Search {
  int k, n, need[64] = {}, map[64] = {}, row[64] = {}, order[64][32] = {};
  vector<B> words;
  void visit(int d, int tie, int missed) {
    if (d == n) {
      int a[9] = {};
      for (int j = 0; j < k; j++) {
        int s = 0;
        for (int u = 1; u < n; u *= 2)
          if (row[u] >> j & 1) s |= u;
        a[j] = map[s];
      }
      sort(a, a + k);
      B z = 0;
      for (int j = 0; j < k; j++) z = (z << 6) | a[j];
      words.push_back(z);
      return;
    }
    int lim = 1 << k;
    for (int i = 0; i < lim / 64; i++) {
      B u = all.adj[tie][i];
      if (d * 2 == n) u &= all.cover[missed][i];
      for (int l = 0; l < d && u; l++) {
        int j = order[d][l];
        u &= all.avoid[row[j]][need[d + j]][i];
      }
      while (u) {
        int a = countr_zero(u) + 64 * i;
        u &= u - 1;
        for (int j = 0; j < d; j++) row[d + j] = a ^ row[j];
        visit(2 * d, tie & ~(a ^ (a << 1)), missed & ~a);
      }
    }
  }
  void run(int idx) {
    cin >> k >> n;
    assert((k == 8 || k == 9) && (n == 32 || n == 64));
    for (int i = 1; i < n; i++) {
      cin >> need[i];
      assert(need[i] <= k && need[i] >= 1);
    }
    for (int i = 0; i < n; i++) cin >> map[i];
    for (int d = 1; d < n; d *= 2) {
      for (int i = 0; i < d; i++) order[d][i] = i;
      sort(order[d], order[d] + d,
           [&](int a, int b) { return need[d + a] > need[d + b]; });
    }
    visit(1, (1 << k) - 2, (1 << k) - 1);
    sort(words.begin(), words.end());
    assert(adjacent_find(words.begin(), words.end()) == words.end());
    cout << idx << " " << k << " " << words.size();
    for (B w : words) cout << " " << w;
    cout << endl;
  }
};
int main() {
  int i;
  while (cin >> i) {
    Search s;
    s.run(i);
  }
}
