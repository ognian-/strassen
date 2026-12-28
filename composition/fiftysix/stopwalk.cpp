// Read the original legal graph under each globally consistent naming.
// Keep physical traversal and improved positional repair separately billed.
#include "../fiftyfour/_shift.hpp"
#include <cstdint>
#include <map>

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
    map<Schedule, pair<int, Price>> memo;
    for (auto &o : names) {
      Walk v(g, o);
      bool ok = v.opening() && v.finish();
      assert(ok && v.length == 48);
      auto [it, add] = memo.try_emplace(v.path);
      if (add) {
        Shift s(g, v.path, 18, 4);
        s.budget = 2048;
        s.stop_at_floor = true;
        Schedule target;
        auto p = s.run(target);
        assert(p <= v.charge && s.work <= 1506 && p[1] + p[2] == p[0]);
        it->second = {s.work, p};
      }
      auto [extra, bill] = it->second;
      array<int32_t, 7> row{id,          v.work,  extra,  v.charge[1],
                            v.charge[2], bill[1], bill[2]};
      cout.write(reinterpret_cast<char *>(row.data()), sizeof(row));
    }
  }
}
