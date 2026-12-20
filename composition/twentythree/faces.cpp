// Direct submenu exhaustions. Fingerprints partition work only. Every
// candidate collision is rechecked coefficient by coefficient.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using V = int64_t;
struct Key {
  uint64_t hash;
  int m;
  bool operator<(const Key &y) const {
    return hash < y.hash || (hash == y.hash && m < y.m);
  }
};
int main() {
  vector<V> global(65536);
  for (auto &x : global)
    cin >> x;
  for (int n = 0; n <= 16; n++) {
    int count = 0, fails = 0;
    array<int, 4> sample{};
    for (int sel = 0; sel < 65536; sel++) {
      if (__builtin_popcount(sel) != n)
        continue;
      count++;
      int N = 1 << n;
      vector<int> label(N), live(N);
      vector<V> e(N), z(N);
      for (int m = 0, k = 0; m < N; m++, k = (k - sel) & sel) {
        label[m] = k;
        e[m] = z[m] = global[k];
      }
      for (int i = 1; i < N; i *= 2)
        for (int j = 0; j < N; j++)
          if (!(j & i))
            z[j] += z[j | i];
      auto coeff = [&](int m, int a) -> V {
        if (a & m)
          return V(0);
        V total = 0;
        for (int s = a;; s = (s - 1) & a) {
          total +=
              z[m | s] * array<int, 4>{1, -2, 4, -8}[__builtin_popcount(s)];
          if (!s)
            return total * (1LL << __builtin_popcount(m)) + V(0);
        }
      };
      vector<Key> keys;
      keys.reserve(N);
      for (int m = N - 1; m >= 0; m--) {
        uint64_t h = e[m];
        auto add = [&](V x) {
          h ^= uint64_t(x) + 0x9e3779b97f4a7c15ULL + (h << 6) + (h >> 2);
        };
        add(coeff(m, 0));
        for (int i = 1; i < N; i *= 2) {
          if (!(m & i)) {
            live[m] |= live[m | i];
            if (e[m] != e[m | i])
              live[m] |= i;
          }
          add(coeff(m, i));
        }
        keys.push_back({h, m});
      }
      sort(keys.begin(), keys.end());
      bool fail = false;
      for (int i = 0; i < N && !fail;) {
        int j = i + 1;
        while (j < N && keys[j].hash == keys[i].hash)
          j++;
        if (j > i + 1) {
          // Histories with the same live labels have identical continuations.
          vector<int> reps;
          for (int k = i; k < j && !fail; k++) {
            int m = keys[k].m;
            bool newrep = true;
            for (int t : reps) {
              if (live[m] == live[t]) {
                newrep = false;
                break;
              }
              if (e[m] != e[t] || coeff(m, 0) != coeff(t, 0))
                continue;
              bool equal = true;
              for (int a = 1; a < N && equal; a *= 2) {
                equal = coeff(m, a) == coeff(t, a);
                for (int b = 1; b < a && equal; b *= 2) {
                  equal = coeff(m, a | b) == coeff(t, a | b);
                  for (int c = 1; c < b && equal; c *= 2)
                    equal = coeff(m, a | b | c) == coeff(t, a | b | c);
                }
              }
              if (equal) {
                fail = true;
                if (!fails) {
                  int s = 0;
                  while (s < N && e[s | m] == e[s | t])
                    s++;
                  assert(s < N);
                  sample = {sel, label[t], label[m], label[s]};
                }
                fails++;
                break;
              }
            }
            if (newrep)
              reps.push_back(m);
          }
        }
        i = j;
      }
    }
    cout << n << " " << count << " " << fails;
    for (int x : sample)
      cout << " " << x;
    cout << "\n";
    if (fails)
      break;
  }
}
