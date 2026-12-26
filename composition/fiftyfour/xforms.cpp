// Price each supplied collection separately, including the previous
// 15-product control. Emit the execution order of both circuits.
#include "_xorcost.hpp"

int main() {
  int n;
  while (cin >> n) {
    Price p;
    p.t.resize(n);
    for (int &u : p.t)
      cin >> u;
    assert(cin.good() && n <= 16);
    Disjoint d;
    int m = d.solve(p.t, 10);
    assert(m <= 10);
    sort(d.all.begin(), d.all.end(), [](int a, int b) {
      return make_pair(__builtin_popcount(a), a) <
             make_pair(__builtin_popcount(b), b);
    });
    p.check(m);
    assert(p.exact);
    cout << m << " " << p.lower;
    print(d.all);
    print(p.cert);
    cout << "\n";
  }
}
