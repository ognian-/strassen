// Training on the original physical triples, including dead ends.
#include "_shift.hpp"
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  Trees t;
  auto &g = t.g;
  int id;
  while (cin >> id) {
    Labels l = identity_names();
    for (int i = 50; i <= 66; i++)
      cin >> l[i];
    t.start(id);
    Order o(l);
    Walk v(g, o);
    bool ok = v.opening() && v.finish();
    Optimum d(g);
    auto p = d.visit(g.root);
    cout << id << ' ' << ok << ' ' << v.work << ' ' << v.openWork << ' '
         << v.length << ' ' << d.work;
    for (int h : p)
      cout << ' ' << h;
    for (int h : v.charge)
      cout << ' ' << h;
    assert(ok == (p != infinity));
    if (ok) {
      auto x = g.root;
      for (int gate : v.path) {
        auto y = g.next(x, gate);
        auto q = d.visit(y);
        Optimum solo(g);
        assert(solo.visit(x) == p);
        cout << ' ' << o.name[gate] << ' ' << x.h << ' ' << solo.work << ' '
             << o.name[d.table.at(x.m).gate];
        for (int i = 0; i < 3; i++)
          cout << ' ' << q[i] + prices(x.h)[i] - p[i];
        p = q;
        x = y;
      }
      for (int cut : {1, 18})
        for (int r : {1, 2, 3, 4, 5, 6}) {
          Shift s(g, v.path, cut, r);
          Schedule e;
          auto c = s.run(e);
          assert(c <= v.charge);
          for (int k : c)
            cout << ' ' << k;
          cout << ' ' << s.work << ' ' << s.probes << ' ' << s.traversed << ' '
               << s.nodes.size();
        }
    }
    cout << '\n';
  }
}
