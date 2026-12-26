// Distinct intervening survivors. The arrays here are an independent audit,
// never storage charged to a live policy.
#include <array>
#include <cassert>
#include <iostream>
#include <vector>

using namespace std;

struct Last {
  vector<int> F;
  int size = 0;
  explicit Last(int n) : F(n + 1) {}
  void update(int i, int change) {
    size += change;
    for (; i < (int)F.size(); i += i & -i)
      F[i] += change;
  }
  int rank(int t) {
    if (!t)
      return 1000000000;
    int r = size + 1;
    for (int j = t; j; j &= j - 1)
      r -= F[j];
    return r;
  }
  int move(int prev, int now) {
    int r = rank(prev);
    if (prev)
      update(prev, -1);
    update(now, 1);
    return r;
  }
};
struct Query {
  int id, pass, marked;
};

int main() {
  int n;
  while (cin >> n) {
    vector<Query> X(n);
    for (auto &[key, mask, h] : X)
      cin >> key >> mask >> h;
    vector<int> base(n);
    for (int P = 0; P < 127; ++P) {
      Last all(n), C(n), H(n);
      vector<int> prior(n);
      struct Bill {
        int missed[128]{};
        int hits = 0, gain = 0, lost = 0, hot = 0;
      };
      array<Bill, 6> b{};
      for (int i = 0; i < n; ++i) {
        auto [key, mask, h] = X[i];
        if ((P & mask) != P) {
          for (int j = 0; j < 6; ++j)
            b[j].lost += base[i] >> j & 1;
          continue;
        }
        int p = prior[key];
        prior[key] = i + 1;
        int r = all.move(p, i + 1), t = (h ? H : C).move(p, i + 1);
        assert(t <= r);
        int j = 0;
        for (int cap : {96, 283, 2331}) {
          int q = (cap + 3) / 4;
          for (bool ok : {r <= cap, t <= (h ? q : cap - q)}) {
            bool earlier = base[i] >> j & 1;
            auto &c = b[j];
            if (ok) {
              c.hits++;
              if (h)
                c.hot++;
              if (P)
                c.gain += !earlier;
              else
                base[i] |= 1 << j;
            } else {
              assert(!earlier);
              c.missed[mask]++;
            }
            j++;
          }
        }
      }
      for (auto &c : b) {
        cout << c.hits << " " << c.gain << " " << c.lost << " " << c.hot;
        for (int i = 0; i < 128; ++i)
          if (c.missed[i])
            cout << " " << i << " " << c.missed[i];
        cout << "\n";
      }
    }
  }
}
