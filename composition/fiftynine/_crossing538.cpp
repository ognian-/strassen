// Two simultaneous searches with complementary reduced price cutoffs.
#define main single_run
#include "_chords.cpp"
#undef main
struct Side : Search {
  vector<int> limits;
  long long beyond = 0, contacts = 0, equal = 0, actual = 0;
  bool capped = false, found = false;
  bool rev;
  const Side *other;
  vector<uint64_t> route_hash;
  Z raw{};
  uint64_t stamp = 0;
  int L1 = 0;
  Side(const Tape &g, int depth, size_t stop, int test, int theta,
       const Side *opp)
      : Search(g, depth, stop, test), limits(g.n), rev(opp != nullptr),
        other(opp), route_hash(g.n) {
    auto p = route(g);
    for (int x = 0; x < g.n; x++) {
      int free = cap - g.distances[0][x] - g.distances[1][x];
      assert(free >= 0);
      limits[x] = rev ? (theta * free) / 100 + 1 : free - (theta * free) / 100;
      for (int j = 1; j <= N; j++)
        route_hash[x] += p[x][j] * label[j];
    }
    origin = delta;
  }
  void change(int t, int a) {
    int i = abs(t), q = t > 0 ? a : -a;
    stamp += label[i] * q;
    L1 -= abs(raw[i]);
    raw[i] += q;
    L1 += abs(raw[i]);
  }
  int slot(int x, uint64_t f) const {
    uint64_t a = (f + x) * 0x9e3779b97f4a7c15ull;
    return int((a ^ (a >> 32)) & (buckets.size() - 1));
  }
  bool match(const Side &s, int k, int sign) const {
    Z v = raw;
    while (k > 0) {
      auto &b = s.words[k];
      int t = s.g.E[b.edge].t;
      v[abs(t)] += t > 0 ? sign : -sign;
      k = b.parent;
    }
    return v == Z{};
  }
  void inspect(int x, int l) {
    ++contacts;
    for (int i = other->buckets[other->slot(x, -stamp)]; i >= 0;
         i = other->words[i].next) {
      auto &v = other->words[i];
      if (v.vertex == x && v.depth + l <= 2 * depth && v.stamp == -stamp) {
        ++equal;
        if (match(*other, i, 1))
          found = true;
      }
    }
  }
  void run(int x, int slack, int l, int parent = -1, int edge = -1) {
    if (found || capped)
      return;
    ++visits;
    if (rev && slack < limits[x]) {
      inspect(x, l);
      return;
    }
    if (slack < limits[x]) {
      beyond++;
      return;
    }
    if (L1 + l > 2 * depth) {
      actual++;
      return;
    }
    for (int j = 0; j < len; j++) {
      int i = active[j], q = delta[i];
      if ((mode & 1) && needs[x][q < 0 ? i : N + i] > slack) {
        sign++;
        return;
      }
      if ((mode & 2) && q % 2 && needs[x][2 * N + i] > slack) {
        odd++;
        return;
      }
    }
    assert(key == stamp + route_hash[x]);
    if (x == g.finish && !L1) {
      found = true;
      return;
    }
    if (l >= 2 * depth)
      return;
    int a = slot(x, stamp);
    for (int i = buckets[a]; i >= 0; i = words[i].next) {
      auto &v = words[i];
      if (v.stamp == stamp && v.vertex == x && v.depth <= l &&
          match(*this, i, -1)) {
        ++duplicates;
        return;
      }
    }
    int id = words.size();
    if (words.size() >= stop) {
      capped = true;
      return;
    }
    words.push_back({stamp, x, l, parent, edge, buckets[a]});
    buckets[a] = id;
    const auto &d = g.distances[1];
    for (int j : g.edges[0][x]) {
      auto e = g.E[j];
      int z = slack + d[x] - d[e.b] - e.w();
      if (z < 0)
        continue;
      for (auto [i, q] : h[j])
        add(i, q);
      change(e.t, 1);
      run(e.b, z, l + 1, id, j);
      change(e.t, -1);
      for (auto [i, q] : h[j])
        add(i, -q);
    }
  }
  void summary() const {
    cout << "side " << int(rev) << " " << int(capped) << " " << int(found)
         << " " << visits << " " << sign << " " << odd << " " << duplicates
         << " " << beyond << " " << actual << " " << contacts << " " << equal
         << " " << words.size() << endl;
  }
};
int main(int argc, char **argv) {
  assert(argc >= 5);
  Tape g;
  g.load(argv[1]);
  g.build();
  int depth, scale, theta = atoi(argv[2]), mode = atoi(argv[3]);
  size_t stop = atoll(argv[4]);
  cin >> depth >> scale;
  assert(theta >= 0 && theta <= 100 && depth >= 50 && depth <= 64);
  unit = 1;
  if (!g.cut(2 * depth, 2 * depth, false))
    return 0;
  tariff(scale);
  if (!g.cut(2 * depth * unit, 4096))
    return 0;
  auto flip = [](Tape &p) {
    for (auto &e : p.E)
      swap(e.a, e.b);
    swap(p.start, p.finish);
    p.build();
    swap(p.distances[0], p.distances[1]);
  };
  if (argc > 5)
    flip(g);
  Tape r = g;
  flip(r);
  Side left(g, depth, stop, mode, theta, nullptr);
  left.run(g.start, left.cap - g.distances[1][g.start], 0);
  left.summary();
  if (left.capped || left.found)
    return 0;
  Side right(r, depth, stop, mode, theta, &left);
  right.run(r.start, right.cap - r.distances[1][r.start], 0);
  right.summary();
}
