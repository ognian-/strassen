// Make a balanced departure from a paid word by going out along a
// reversible old walk, using the new letter and undoing the whole trip.
#include "_exterior.hpp"
using namespace exterior;
// The last start of a shortest route can be propagated forward.
// Propagate the mask of attainable clients back down the same layers.
static void times(const Network &g, const map<int, vector<int>> &fresh,
                  const set<int> &clients, const vector<int> &slots) {
  using U = unsigned long long;
  assert(clients.size() <= 64);
  int n = g.positions();
  vector<int> h(n, INF), latest(n, -1), queue;
  vector<vector<int>> down(n);
  map<int, int> index;
  for (int x : clients)
    index[x] = index.size();
  for (int j = 1; j < int(slots.size()); ++j) {
    int a = slots[j];
    if (h[a] == INF)
      queue.push_back(a);
    h[a] = 0;
    latest[a] = j;
  }
  vector<int> want(clients.size(), INF);
  vector<U> mask(n);
  for (int k = 0; k < int(queue.size()); ++k) {
    int a = queue[k];
    if (fresh.count(a))
      for (int r : fresh.at(a)) {
        int j = index.at(newvalue[abs(r)]);
        want[j] = min(want[j], h[a] + 1);
        if (want[j] == h[a] + 1)
          mask[a] |= U(1) << j;
      }
    for (auto [b, r] : g.out[a]) {
      if (h[b] <= h[a])
        continue;
      bool ok = false;
      for (auto e : g.out[b])
        if (e.v == a && e.l == -r)
          ok = true;
      if (!ok)
        continue;
      if (h[b] == INF)
        queue.push_back(b);
      h[b] = h[a] + 1;
      latest[b] = max(latest[b], latest[a]);
      down[b].push_back(a);
    }
  }
  map<U, int> calendar;
  for (auto it = queue.rbegin(); it != queue.rend(); ++it) {
    int a = *it;
    if (!mask[a])
      continue;
    int &v = calendar[mask[a]];
    v = max(v, h[a] + latest[a]);
    for (int q : down[a])
      mask[q] |= mask[a];
  }
  U from = 0;
  vector<int> last(clients.size(), 0);
  for (int j = int(slots.size()) - 1; j >= 1; --j) {
    from |= mask[slots[j]];
    if (from)
      calendar[from] = max(calendar[from], j);
    for (int v = 0; v < int(last.size()); ++v)
      if ((from >> v) & 1)
        last[v] = max(last[v], j);
  }
  for (auto [x, j] : index)
    cout << "price " << x << " " << want[j] << " " << last[j] << "\n";
  for (auto [m, t] : calendar)
    cout << "deadline " << m << " " << t << "\n";
}
int main() {
  read();
  Network g;
  map<int, vector<int>> fresh;
  auto accept = [](const State &, const State &, Move, int r) {
    return r <= OLD;
  };
  auto record = [&](int i, const State &s, State &t, Move z, Tag id, int v) {
    if (abs(v) <= OLD)
      return;
    auto y = t;
    y.step();
    if (y.k != s.k)
      return;
    if (z.n == 1) {
      if (t.k == 16 || !t.missing(seq[t.k]))
        return;
      auto f = seq[t.k];
      if (t.owes(id.a) || t.owes(id.b) || f.a == id.a || f.a == id.b ||
          (f.n == 2 && (f.b == id.a || f.b == id.b)))
        return;
    }
    fresh[i].push_back(v);
  };
  bool ok = g.construct(accept, record);
  assert(ok && g.arcs == 134515);
  int len;
  while (cin >> len) {
    vector<int> src(g.positions(), -1), tag(g.positions(), 0),
        prev(g.positions(), -1), visits;
    int t = 0;
    vector<int> slots;
    for (int j = 0; j < len; ++j) {
      slots.push_back(t);
      int r;
      cin >> r;
      if (j && src[t] < 0) {
        src[t] = j;
        visits.push_back(t);
      }
      int v = -1;
      for (auto e : g.out[t])
        if (e.l == r) {
          assert(v < 0);
          v = e.v;
        }
      assert(v >= 0);
      t = v;
    }
    assert(t == g.ids.at(goal));
    set<int> found;
    for (int h = 0; h < int(visits.size()); ++h) {
      int a = visits[h];
      for (int r : fresh[a]) {
        int x = newvalue[abs(r)];
        if (!found.insert(x).second)
          continue;
        vector<int> path{r};
        for (int j = a; prev[j] >= 0; j = prev[j])
          path.push_back(tag[j]);
        cout << "trip " << x << " " << src[a];
        for (auto i = path.rbegin(); i != path.rend(); ++i)
          cout << " " << *i;
        cout << "\n";
      }
      for (auto [b, r] : g.out[a]) {
        if (src[b] >= 0)
          continue;
        bool legal = false;
        for (auto e : g.out[b])
          if (e.v == a && e.l == -r)
            legal = true;
        if (!legal)
          continue;
        src[b] = src[a];
        tag[b] = r;
        prev[b] = a;
        visits.push_back(b);
      }
    }
    times(g, fresh, found, slots);
    cout << "paid " << len << " " << visits.size() << " " << found.size()
         << "\n";
  }
}
