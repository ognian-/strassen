// Distinguish the three different midpoint debts at the one equal-live
// entrance. The physical guards and all signed splits are unchanged.
#define main archived_cut
#include "../fiftynine/_freecut.cpp"
#undef main
int main() {
  setup();
  int n;
  cin >> n;
  while (n--) {
    int a, b, w;
    cin >> a >> b >> w;
    fee.emplace(label(a, b), w);
  }
  for (int i = 0, u; i < 31; i++)
    cin >> u;
  int visits;
  State root;
  root.k = 5;
  struct Parent {
    const State *prev;
    Move action;
    int price;
  };
  while (cin >> visits >> root.n >> root.m) {
    for (int i = 0; i < root.n + root.m; i++)
      assert(cin >> root.v[i]);
    unordered_map<State, Parent, Hash, Same> table;
    std::deque<const State *> layers[21];
    layers[0].push_back(&root);
    table.emplace(root, Parent{nullptr, {}, 0});
    bool heard = false;
    auto witness = [&](int slot, int k, const State *p) {
      cout << "w " << slot << " " << k << " " << p->k << " " << p->n << " "
           << p->m;
      for (int j = 0; j < p->n + p->m; j++)
        cout << " " << p->v[j];
      while (p) {
        auto [q, z, cost] = table.at(*p);
        if (q)
          cout << " " << z.n << " " << z.a << " " << z.b << " " << z.c;
        p = q;
      }
      cout << endl;
    };
    int left = visits;
    for (int k = 0; k <= 18; k++) {
      int done = 0;
      bool end = false;
      auto &b = layers[k];
      while (!b.empty()) {
        auto z = b.front();
        b.pop_front();
        if (table.at(*z).price < k)
          continue;
        if (!heard && (z->has(2868793) || z->has(2871097))) {
          witness(0, k, z);
          heard = true;
        }
        if (z->k >= 6) {
          witness(1, k, z);
          end = true;
          break;
        }
        if (--left < 0)
          break;
        ++done;
        z->branches(true, [&](State &t, Move r) {
          int w = r.n == 2 ? cost(r.a, r.b, true) : cost(r.b, r.c, false);
          t.step();
          if (k + w > 18)
            return;
          Parent report{z, r, k + w};
          auto [f, ok] = table.emplace(t, report);
          if (!ok && f->second.price <= k + w)
            return;
          f->second = report;
          layers[k + w].push_back(&f->first);
        });
      }
      cout << "l " << k << " " << done << " " << table.size() << " " << end
           << " " << (left < 0) << endl;
      if (end || left < 0)
        break;
    }
    cout << "-\n";
  }
}
