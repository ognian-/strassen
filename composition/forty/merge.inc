// Both children of a reduced box form one reusable result. Physical
// multiplicities weight every logical search counter, including leaves.
using Key = pair<pair<Point, Point>, vector<Rule>>;
map<Key, int> cache_boxes;
void retain(const Box &z, const Stack &all) {
  set<Rule> live;
  for (auto group : all)
    for (auto a : *group) {
      Z upper = a[10];
      for (int i = 0; i < 10; i++) {
        upper += a[i] * (a[i] > 0 ? z.hi[i] : z.lo[i]);
        if (z.hi[i] == z.lo[i]) {
          a[10] += a[i] * z.lo[i];
          a[i] = 0;
        }
      }
      if (upper <= 0)
        continue;
      Z g = 0;
      for (auto v : a)
        g = std::gcd(g, v);
      if (g > 1)
        for (auto &v : a)
          v /= g;
      live.insert(a);
    }
  cache_boxes[{{z.lo, z.hi}, vector<Rule>(live.begin(), live.end())}]++;
}
void solve_boxes(long long &nodes) {
  using Entry = map<Key, int>::value_type;
  vector<const Entry *> queue;
  for (auto &e : cache_boxes)
    queue.push_back(&e);
  set<Point> answers;
  array<long long, 10> logical{};
  long long real = 0, reuse = 0;
#pragma omp parallel for schedule(dynamic, 8) reduction(+ : real, reuse)
  for (int k = 0; k < (int)queue.size(); k++) {
    const auto &[key, mult] = *queue[k];
    Box b;
    b.lo = key.first.first;
    b.hi = key.first.second;
    Rules reduced;
    reduced.assign(key.second.begin(), key.second.end());
    fill(work + 5, work + 10, 0);
    found.clear();
    bool done = visit(b, {&reduced});
    assert(done);
    real += work[5];
    reuse += mult - 1;
#pragma omp critical
    {
      for (int j = 5; j < 10; j++)
        logical[j] += mult * work[j];
      answers.insert(found.begin(), found.end());
    }
  }
  found = move(answers);
  nodes = logical[5];
  for (int j = 5; j < 10; j++)
    work[j] = logical[j];
  cout << -2 << " " << queue.size() << " " << reuse << " " << real << endl;
}
