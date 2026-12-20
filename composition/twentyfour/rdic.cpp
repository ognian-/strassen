// Lifted flags, prices and row packing are identical to the XXIII experiment.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main archived_rdic_main
#include "../twentythree/rdic.cpp"
#undef main
#pragma GCC diagnostic pop
struct History {
  U drop;
  unsigned labels;
  Prices prices;
};
vector<History> histories;
unsigned optimal(const Prices &p) {
  int v = *min_element(p.begin(), p.end());
  unsigned m = 0;
  for (int i = 0; i < 30; i++)
    if (p[i] == v)
      m |= 1u << i;
  return m;
}
int main() {
  for (int i = 0; i < 18; i++) {
    int n;
    cin >> n;
    for (int j = 0; j < n; j++) {
      Row v;
      cin >> v.a >> v.b >> v.c;
      charts[i].push_back(v);
    }
    if (i < 6) {
      start[i + 1] = start[i] + n;
      block[i] = ((U(1) << n) - 1) << start[i];
    }
  }
  assert(start[6] == 47);
  full = (U(1) << 47) - 1;
  U forced, old;
  cin >> forced >> old;
  auto record = [&](U drop) {
    auto p = evaluate(full ^ drop);
    histories.push_back({drop, optimal(p), p});
    cout << "full " << drop;
    for (auto x : p)
      cout << " " << x;
    cout << "\n";
  };
  record(0);
  for (int i = 0; i < 47; i++)
    record(U(1) << i);
  for (int i = 0; i < 47; i++)
    for (int j = 0; j < i; j++)
      record((U(1) << i) | (U(1) << j));
  // Once all compulsory rows are kept, equal visible histories always have
  // equal true winner sets. A single intersection check per history suffices.
  map<U, unsigned> policy;
  for (auto &h : histories) {
    U observed = h.drop & forced;
    if (policy.count(observed))
      assert(policy[observed] == h.labels);
    policy[observed] = h.labels;
    assert(!(h.labels & ~((1u << 0) | (1u << 9) | (1u << 26))));
  }
  int histogram[48][3] = {};
  U witness[48][3] = {};
  long long checks = 0;
  auto better = [](U x, U y) { return y == 0 || x < y; };
  for (int code = 0; code < (1 << 19); code++) {
    U m = forced, bits = full ^ forced;
    for (int j = 0; bits; j++, bits &= bits - 1)
      if (code >> j & 1)
        m |= bits & -bits;
    int mode = 2;
    for (auto &h : histories) {
      auto w = optimal(evaluate(m & ~h.drop));
      checks++;
      if (!(h.labels & w)) {
        mode = 0;
        break;
      }
      if (h.labels != w)
        mode = 1;
    }
    int size = weight(m);
    histogram[size][mode]++;
    if (mode)
      cout << "adequate " << m << " " << mode << "\n";
    if (better(m, witness[size][mode]))
      witness[size][mode] = m;
  }
  for (int size = 28; size <= 47; size++) {
    cout << "size " << size;
    for (int i = 0; i < 3; i++)
      cout << " " << histogram[size][i] << " " << witness[size][i];
    cout << "\n";
  }
  vector<U> panels = {old};
  for (int type = 1; type <= 2; type++) {
    for (int size = 28; size <= 47; size++) {
      U x = type == 1 ? witness[size][1] : 0, y = witness[size][2];
      if (!(x | y))
        continue;
      panels.push_back(x ? x : y);
      break;
    }
  }
  for (U keep : panels) {
    cout << "mask " << keep << "\n";
    for (auto &h : histories) {
      auto p = evaluate(keep & ~h.drop);
      cout << "test " << h.drop << " " << optimal(p) << " "
           << *min_element(p.begin(), p.end()) << "\n";
    }
  }
  cout << "work " << checks << " " << cuts.size() << " " << scores.size()
       << "\n";
}
