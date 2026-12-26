// Independent evaluation of the variable rows. Discard none of the
// syntactically tied contenders, even those precluded by an earlier win.
#include "_smooth.hpp"
#include <map>
using Node = vector<pair<int, int>>;
struct Decision {
  map<Node, int> keys;
  vector<Node> nodes;
  int root(Walk &w, Mark x, int paid, int target) {
    if (!x.m)
      return paid - target;
    tuple<int, int> low{100, 100};
    K cand = 0;
    for (K z = w.g.record(x).arcs; z; z &= z - 1) {
      int i = 19 + countr_zero(z);
      auto y = w.g.next(x, i);
      auto rank = tuple(y.h, -y.q);
      if (rank <= low && w.check(y, 8)) {
        if (rank < low)
          cand = 0;
        cand |= bit(i);
        low = rank;
      }
    }
    if (!cand)
      return 77;
    Node row;
    bool fixed = false;
    for (; cand; cand &= cand - 1) {
      int i = 19 + countr_zero(cand);
      bool mobile = i == 50 || i == 51 || i == 52 || i == 54 || i == 56 ||
                    i == 57 || i == 58 || i == 60 || i == 62 || i == 63;
      if (fixed && !mobile)
        continue;
      fixed |= !mobile;
      int h = root(w, w.g.next(x, i), paid + fee(x.h), target);
      row.emplace_back(i, h);
      if (i < 50)
        break;
    }
    int a = row.front().second;
    if (all_of(row.begin(), row.end(), [&](auto v) { return v.second == a; }))
      return a;
    auto [it, ok] = keys.try_emplace(row, 100 + int(nodes.size()));
    if (ok)
      nodes.push_back(row);
    return it->second;
  }
};
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  Trees t;
  auto &g = t.g;
  Order o(identity_names());
  int id, lo;
  int index[] = {50, 51, 52, 54, 56, 57, 58, 60, 62, 63};
  Decision graph;
  vector<int> roots;
  while (cin >> id >> lo) {
    t.start(id);
    Walk v(g, o);
    bool ok = v.opening();
    assert(ok);
    int h = graph.root(v, v.x, 1, lo);
    assert(h >= 100);
    roots.push_back(h);
  }
  map<int, int> numbering;
  vector<int> distinct;
  for (int h : roots)
    if (numbering.try_emplace(h, int(numbering.size())).second)
      distinct.push_back(h);
  for (int h : roots)
    cout << numbering.at(h) << ' ';
  cout << '\n';
  for (int h : distinct)
    cout << h << ' ';
  cout << '\n';
  for (auto &row : graph.nodes) {
    for (auto [i, h] : row)
      cout << i << ' ' << h << ' ';
    cout << '\n';
  }
  cout << "0\n";
  Labels p = identity_names();
  array<int, 10> perm;
  copy_n(index, 10, perm.begin());
  vector<int> values(100 + graph.nodes.size());
  iota(values.begin(), values.end(), 0);
  map<vector<int>, pair<int, array<int, 10>>> count;
  vector<int> q(distinct.size());
  do {
    for (int i = 0; i < 10; i++)
      p[index[i]] = perm[i];
    int h = 100;
    for (auto &row : graph.nodes) {
      auto it = min_element(row.begin(), row.end(), [&](auto a, auto b) {
        return p[a.first] < p[b.first];
      });
      int key = it->second;
      values[h++] = key < 0 ? key : values[key];
    }
    int j = 0;
    for (int r : distinct) {
      assert(0 <= values[r] && values[r] <= 4);
      q[j++] = values[r];
    }
    auto &b = count[q];
    if (!b.first++)
      b.second = perm;
  } while (next_permutation(perm.begin(), perm.end()));
  for (auto &[v, c] : count) {
    cout << c.first;
    for (int i : c.second)
      cout << ' ' << i;
    for (int k : v)
      cout << ' ' << k;
    cout << '\n';
  }
}
