// Symbolic partition by the entire walk. Depth viability is independent
// of enumeration order, which affects work but cannot change a yes/no.
#include "_shift.hpp"
#include <map>
static constexpr int bills = 3628800;
static constexpr int labels[] = {50, 51, 52, 54, 56, 57, 58, 60, 62, 63};
int idx[68], after[68];
struct Restrictions {
  array<int, 10> preds{}, allowed;
  Restrictions() { allowed.fill(1023); }
  auto operator<=>(const Restrictions &) const = default;
  void before(int a, int b) {
    int i = idx[a], j = idx[b];
    assert(i >= 0 || j >= 0);
    if (i < 0)
      allowed[j] &= after[a];
    else if (j < 0)
      allowed[i] &= ~after[b];
    else
      preds[j] |= 1 << i;
  }
};
struct Sizes {
  map<Restrictions, int> cache;
  int visit(const Restrictions &p) {
    auto [it, add] = cache.try_emplace(p, 0);
    if (!add)
      return it->second;
    int dp[1024] = {1};
    for (int s = 0; s < 1023; s++)
      if (dp[s]) {
        for (int z = s ^ 1023; z; z &= z - 1) {
          int i = countr_zero(unsigned(z));
          if (!(p.preds[i] & ~s) && (p.allowed[i] >> popcount(unsigned(s)) & 1))
            dp[s | 1 << i] += dp[s];
        }
      }
    return it->second = dp[1023];
  }
};
struct Group {
  Walk &v;
  Sizes &sizes;
  int failed = 0, orders = 0, nodes = 0, volume = 0, small = 999, large = -1;
  int64_t total = 0;
  Schedule path{};
  int low = 999, high = -1, loses = 0, runs = 0, unserved = 0, largest = 0;
  int64_t aftersum = 0, charge = 0;
  int canonical = 0, floorPeak = 0, floorPlain = 0, actual = 0;
  int64_t floorCost = 0, floorPrice = 0, plainWork = 0, saved = 0;
  bool example(const Restrictions &r) {
    for (int j = 0; j < 10; j++)
      if (!(r.allowed[j] >> j & 1) || (r.preds[j] >> j))
        return false;
    return true;
  }
  void split(Mark x, int cost, const Restrictions &rules, int ways, int depth) {
    ++nodes;
    if (!x.m) {
      ++orders;
      volume += ways;
      small = min(cost, small);
      large = max(cost, large);
      total += int64_t(cost) * ways;
      if (example(rules)) {
        assert(!canonical);
        canonical = cost;
      }
      if (depth == 8) {
        Shift s(v.g, path, 18, 4);
        Schedule improved;
        auto p = s.run(improved);
        assert(p[0] <= cost);
        Shift tuned(v.g, path, 18, 4);
        tuned.stop_at_floor = true;
        Schedule exact;
        assert(tuned.run(exact) == p && exact == improved &&
               tuned.work <= s.work);
        floorPeak = max(floorPeak, tuned.work);
        floorCost += int64_t(ways) * tuned.work;
        floorPrice += int64_t(ways) * p[0];
        if (example(rules)) {
          floorPlain = tuned.work;
          actual = p[0];
        }
        plainWork += int64_t(ways) * s.work;
        int paid = min(s.work, 2048);
        largest = max(largest, s.work);
        charge += int64_t(paid) * ways;
        if (s.work > 2048) {
          Shift interrupted(v.g, path, 18, 4);
          interrupted.budget = 2048;
          bool ok = false;
          try {
            interrupted.run(exact);
          } catch (Stop &) {
            ok = true;
          }
          assert(ok && interrupted.work == 2048);
          saved += int64_t(ways) * (cost - p[0]);
          p[0] = cost;
          unserved += ways;
        } else if (p[0] < cost) {
          runs += ways;
          Mark u = v.g.root;
          int prev14 = 0;
          for (int i : path) {
            prev14 += max(u.h - 14, 0);
            u = v.g.next(u, i);
          }
          if (p[1] > prev14 || p[2] > cost - prev14)
            loses += ways;
        }
        low = min(low, p[0]);
        high = max(high, p[0]);
        aftersum += int64_t(p[0]) * ways;
      }
      return;
    }
    Option choices[48];
    int n = 0;
    for (K z = v.g.record(x).arcs; z; z &= z - 1) {
      int i = 19 + countr_zero(z);
      choices[n++] = {i, v.g.next(x, i)};
    }
    sort(choices, choices + n);
    // Construct exactly the possible minima of the eligible row under
    // all orderings, before intersecting with the history constraints.
    Option opt[12];
    int m = 0, fix = 0;
    for (int j = 0; j < n; j++) {
      auto &h = choices[j];
      if (m && (h.v.h != opt[0].v.h || h.v.q != opt[0].v.q))
        break;
      if (fix && idx[h.i] < 0)
        continue;
      if (v.check(h.v, depth)) {
        opt[m++] = h;
        if (idx[h.i] < 0) {
          fix = h.i;
          if (fix < 50)
            break;
        }
      }
    }
    if (!m) {
      failed += ways;
      return;
    }
    int next = cost + fee(x.h);
    if (m == 1) {
      path[48 - popcount(x.m)] = opt[0].i;
      return split(opt[0].v, next, rules, ways, depth);
    }
    int assigned = 0;
    for (int j = 0; j < m; j++) {
      auto p = rules;
      for (int l = 0; l < m; ++l)
        if (l != j)
          p.before(opt[j].i, opt[l].i);
      int c = sizes.visit(p);
      if (!c)
        continue;
      assigned += c;
      path[48 - popcount(x.m)] = opt[j].i;
      split(opt[j].v, next, p, c, depth);
    }
    assert(assigned == ways);
  }
  void run(int depth) {
    path[0] = v.path[0];
    split(v.x, v.charge[0], Restrictions{}, bills, depth);
    assert(volume + failed == bills);
    cout << ' ' << failed << ' ' << orders << ' ' << nodes << ' ' << small
         << ' ' << large << ' ' << total << ' ' << canonical;
    if (depth == 8)
      cout << ' ' << low << ' ' << high << ' ' << aftersum << ' ' << charge
           << ' ' << runs << ' ' << unserved << ' ' << largest << ' ' << loses
           << ' ' << floorPeak << ' ' << floorPlain << ' ' << actual << ' '
           << floorCost << ' ' << floorPrice << ' ' << plainWork << ' '
           << saved;
  }
};
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  fill_n(idx, 68, -1);
  for (int j = 0; j < 10; j++) {
    idx[labels[j]] = j;
    for (int i = 1; i < labels[j]; i++)
      after[i] |= 1 << j;
  }
  Sizes sizes;
  assert(sizes.visit(Restrictions{}) == bills);
  Trees t;
  auto &g = t.g;
  Order o(identity_names());
  int id;
  while (cin >> id) {
    t.start(id);
    Walk v(g, o);
    bool ok = v.opening();
    assert(ok);
    cout << id;
    for (int d : {7, 8}) {
      Group u{v, sizes};
      u.run(d);
    }
    cout << '\n';
  }
}
