// Which signed histories can be hidden by literal physical loops?
#include "_span.hpp"
using namespace st;

namespace {
struct Tree {
  int slot, prev, e, depth;
};
void run(int allowed, bool serial, int bound) {
  auto word = paid();
  deque<State> V;
  vector<Tree> path;
  auto h = [&](int i) { return Hash()(V[i]); };
  auto q = [&](int i, int j) { return Same()(V[i], V[j]); };
  unordered_set<int, decltype(h), decltype(q)> ids(100000, h, q);
  auto place = [&](const State &a, Tree z) {
    int l = V.size();
    V.push_back(a);
    auto [p, ok] = ids.insert(l);
    if (ok)
      path.push_back(z);
    else
      V.pop_back();
    return *p;
  };
  auto stem = [&](int i) {
    vector<int> d;
    while (path[i].prev >= 0) {
      d.push_back(path[i].e);
      i = path[i].prev;
    }
    reverse(d.begin(), d.end());
    return d;
  };
  State p = first;
  for (int j = 1; j < int(word.size()); j++) {
    assert(outstanding(p) == 0);
    if (!serial && j != 30 && j != 44 && j != 76) {
      st::act(p, word[j]);
      continue;
    }
    int b = V.size();
    int r = place(p, {j, -1, 0, 0});
    st::act(p, word[j]);
    if (r < b) {
      cout << "slot " << j << " " << path[r].slot << "\n";
      continue;
    }
    int edges = 0, closures = 0, extent = 0;
    set<vector<int>> seen;
    Lattice basis;
    set<int> labels;
    for (int i = b; i < int(V.size()); i++) {
      if (int(V.size()) > bound) {
        cout << "stop " << i << " " << V.size() << " " << j << endl;
        return;
      }
      auto &s = V[i];
      int x = serial ? outstanding(s) : 0;
      assert(x >= 0);
      int d = path[i].depth;
      extent = max(extent, d);
      branches(s, [&](int e) {
        if (x && abs(e) > OLD && newvalue[abs(e)] != x)
          return;
        if (e > 0 && !old[types[e].u] && loans_out(s) >= allowed)
          return;
        auto v = s;
        st::act(v, e);
        if (v.k != s.k)
          return;
        // An opening with no fixed advance always reverses.
        // For a payment, check that its inverse is a legal opening.
        if (e < 0) {
          auto [a, c, y] = types[-e];
          if (v.k == 16 || !v.missing(seq[v.k]) || v.owes(a) || v.owes(c))
            return;
          Move z = seq[v.k];
          if (z.a == a || z.a == c || (z.n == 2 && (z.b == a || z.b == c)))
            return;
        }
        ++edges;

        if (!serial && d == 12) {
          int l = V.size();
          V.push_back(v);
          bool fresh = !ids.count(l);
          V.pop_back();
          if (fresh) {
            --edges;
            return;
          }
        }
        labels.insert(abs(e));
        int k = place(v, {j, i, e, d + 1});
        assert(path[k].slot == j);
        if (k >= i)
          return;
        assert(path[k].depth + 1 == d);
        if (!allowed && serial && (j == 30 || j == 44 || j == 76) && d <= 12)
          cout << "edge " << j << " " << i - b << " " << k - b << " " << e
               << " " << d << "\n";
        if (path[i].prev == k)
          return;
        ++closures;
        int a = i, c = k;
        vector<int> l{e};
        while (a != c) {
          if (path[a].depth >= path[c].depth) {
            l.push_back(path[a].e);
            a = path[a].prev;
          } else {
            l.push_back(-path[c].e);
            c = path[c].prev;
          }
        }
        sort(l.begin(), l.end(), [](int a, int b) { return abs(a) < abs(b); });
        int w = 0;
        for (int z : l) {
          if (w > 0 && l[w - 1] == -z)
            --w;
          else
            l[w++] = z;
        }
        if (!w)
          return;
        l.resize(w);
        if (l[0] < 0)
          for (int &z : l)
            z = -z;
        if (!seen.insert(l).second)
          return;
        if ((allowed || !serial) && !basis.insert(l))
          return;
        auto A = stem(i), B = stem(k);
        cout << "cycle " << j;
        for (int t : A)
          cout << " " << t;
        cout << " " << e;
        for (auto t = B.rbegin(); t != B.rend(); ++t)
          cout << " " << -*t;
        cout << "\n";
      });
    }
    assert(edges == 2 * (int(V.size()) - b - 1 + closures));
    cout << "root " << j << " " << V[r].k << " " << int(V.size()) - b << " "
         << edges << " " << closures << " " << extent << " " << labels.size()
         << " " << seen.size() << endl;
  }
  assert(Same()(p, goal));
  cout << "total " << V.size() << endl;
}
} // namespace
int main(int argc, char **argv) {
  assert(argc == 4);
  st::init();
  run(atoi(argv[1]), atoi(argv[2]), atoi(argv[3]));
}
