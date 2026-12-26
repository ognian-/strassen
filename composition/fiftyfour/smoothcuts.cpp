// Independent backward optimum for each complete physical program.
// Also price the first 18 and 19 gates of the canonical directed walk.
#include "_smooth.hpp"
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  Trees t;
  auto &g = t.g;
  Order o(identity_names());
  int id;
  while (cin >> id) {
    t.start(id);
    Walk v(g, o);
    bool ok = v.opening() && v.finish();
    assert(ok);
    Optimum d(g);
    auto p = d.visit(g.root);
    cout << id << ' ' << v.work << ' ' << d.work;
    for (int h : p)
      cout << ' ' << h;
    for (int h : v.charge)
      cout << ' ' << h;
    auto x = g.root;
    Price incurred{};
    for (int j = 0; j < 48; j++) {
      int gate = v.path[j];
      auto y = g.next(x, gate);
      auto q = d.visit(y);
      int r = fee(x.h) + q[0] - p[0];
      assert(r >= 0 && (!r || y.h >= x.h));
      if (j == 18) {
        for (int h : incurred + p)
          cout << ' ' << h;
        cout << ' ' << gate << ' ' << d.table.at(x.m).gate << ' '
             << q[1] + prices(x.h)[1] - p[1] << ' '
             << q[2] + prices(x.h)[2] - p[2];
      }
      incurred = incurred + prices(x.h);
      x = y;
      p = q;
    }
    assert(x.m == 0 && incurred == v.charge);
    // Revisit each node using the same memo. Do not mix this audit
    // of regret with the walk's forward edge charge.
    x = g.root;
    for (int gate : v.path) {
      auto y = g.next(x, gate);
      cout << ' ' << fee(x.h) + d.visit(y)[0] - d.visit(x)[0];
      x = y;
    }
    cout << '\n';
  }
}
