// Frozen deployment. Compare a one-step restriction, the frozen suffix,
// waiting one more gate, and permitting every gate after the opening.
#include "_absent.hpp"
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  Trees t;
  auto &g = t.g;
  int n;
  cin >> n;
  vector<Order> names;
  while (n--) {
    Labels p = identity_names();
    for (int i = 50; i <= 66; i++)
      cin >> p[i];
    names.emplace_back(p);
  }
  int id;
  while (cin >> id) {
    t.start(id);
    cout << id;
    int request = 0;
    if (names.empty()) {
      cin >> request;
      assert(request < 0);
      Labels p = identity_names();
      for (int i = 50; i <= 66; i++)
        cin >> p[i];
      names.emplace_back(p);
    }
    Schedule initial{};
    // Only the positional repairs are memoized across identical plans.
    // Charge for a complete installation on each run regardless of reuse.
    struct Repairs {
      array<Schedule, 3> path;
      array<int, 4> cost;
      int near;
    };
    vector<pair<Schedule, Repairs>> memo;
    for (auto &o : names) {
      Walk v(g, o);
      bool ok = v.opening() && v.finish();
      cout << ' ' << v.work << ' ' << v.openWork << ' ' << v.length;
      if (!ok) {
        for (int j = 0; j < 23; j++)
          cout << " -1";
        continue;
      }
      if (&o == &names.front())
        initial = v.path;
      auto h = find_if(memo.begin(), memo.end(),
                       [&](auto &a) { return a.first == v.path; });
      if (h == memo.end()) {
        Repairs r{};
        Schedule u;
        Shift base(g, v.path, 1, 1);
        auto p = base.run(u);
        assert(p == v.charge);
        r.near = base.work;
        for (int j = 0; j < 3; j++) {
          Shift s(g, v.path, array<int, 3>{18, 19, 1}[j], 4);
          p = s.run(r.path[j]);
          assert(p <= v.charge);
          r.cost[j] = s.work;
          if (!j)
            r.cost[3] = s.probes;
        }
        memo.push_back({v.path, r});
        h = prev(memo.end());
      }
      auto &z = h->second;
      cout << ' ' << (v.path == initial) << ' ' << v.path[18] << ' ' << z.near;
      for (int w : z.cost)
        cout << ' ' << w;
      auto post = [&](const Schedule &a) {
        auto b = materialize(g, o, a, request ? &cout : nullptr);
        if (request)
          for (int i : a)
            cout << ' ' << o.name[i];
        for (int v : b)
          cout << ' ' << v;
        return b;
      };
      auto b = post(v.path);
      auto c = post(z.path[0]);
      auto d = post(z.path[1]);
      auto e = post(z.path[2]);
      auto sum = [](const Bill &a) { return a[0] + a[1]; };
      assert(sum(e) <= sum(c) && sum(c) <= sum(d) && sum(d) <= sum(b));
    }
    if (request)
      names.clear();
    cout << '\n';
  }
}
