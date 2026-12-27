#include "../fiftyfour/_absent.hpp"
#include <cstdint>
#include <map>
// The backward audit observes both realized schedules. Its separate
// accounting never contributes an uncharged choice of physical name.
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  Trees t;
  auto &g = t.g;
  int n;
  cin >> n;
  vector<Order> names;
  while (n--) {
    auto x = identity_names();
    for (int i = 50; i <= 66; i++)
      cin >> x[i];
    names.emplace_back(x);
  }
  int id;
  while (cin >> id) {
    t.start(id);
    Optimum exact(g);
    auto floor = exact.visit(g.root);
    map<Schedule, pair<Schedule, array<int, 2>>> memo;
    for (auto &o : names) {
      Walk v(g, o);
      bool ok = v.opening() && v.finish();
      assert(ok && v.length == 48);
      auto [it, add] = memo.try_emplace(v.path);
      if (add) {
        Shift s(g, v.path, 18, 4);
        s.budget = 2048;
        Schedule target;
        int failed = 0;
        try {
          auto p = s.run(target);
          assert(p <= v.charge);
        } catch (Stop &) {
          failed = 1;
          target = v.path;
          assert(s.work == 2048);
        }
        it->second = {target, {s.work, failed}};
      }
      for (int j : {0, 1}) {
        auto &path = j ? it->second.first : v.path;
        auto b = materialize(g, o, path);
        auto x = g.root;
        array<uint8_t, 48> harm{};
        int sum = 0;
        for (int i = 0; i < 48; i++) {
          auto y = g.next(x, path[i]);
          int d = fee(x.h) + exact.visit(y)[0] - exact.visit(x)[0];
          assert(0 <= d && d < 256);
          harm[i] = uint8_t(d);
          sum += d;
          x = y;
        }
        assert(sum == b[0] + b[1] - floor[0]);
        int start = v.work, extra = j ? it->second.second[0] : 0;
        array<int32_t, 11> row{
            id,       start,    extra,   j ? it->second.second[1] : 0,
            b[0],     b[1],     b[2],    b[3],
            floor[0], floor[1], floor[2]};
        cout.write(reinterpret_cast<char *>(row.data()), 44);
        cout.write(reinterpret_cast<char *>(harm.data()), 48);
      }
    }
  }
}
