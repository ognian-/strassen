// Simultaneous width and IX windows. All charges are affine in the ten
// counts. Tighten coordinate bounds with both the comparisons and their
// sums with multiples of the budget before subdividing a surviving box.
#include "compact.cpp"
#include <map>
#include <numeric>
#include <set>
using Point = array<int, 10>;
struct Box {
  Point lo{}, hi{};
  bool intersect(const Box &b) {
    int paid = 0;
    for (int i = 0; i < 10; i++) {
      lo[i] = max(lo[i], b.lo[i]);
      hi[i] = min(hi[i], b.hi[i]);
      if (lo[i] > hi[i])
        return false;
      paid += lo[i];
    }
    return paid <= budget;
  }
  static int budget;
};
int Box::budget;
using Rule = array<Z, 11>;
struct Rules : vector<Rule> {
  void compare(Row a, Row b, int side, bool after, int strict = 0) {
    Rule t;
    for (int j = 0; j < 10; j++)
      t[j] = a[j + 2] - b[j + 2];
    t[10] = a[side] - b[side] + strict + after * t[edit];
    t[edit] = 0;
    // An affine constraint on the budget simplex may be vacuous.
    if (t[10] +
            Box::budget * max(0LL, *max_element(t.begin(), t.begin() + 10)) <=
        0)
      return;
    push_back(t);
    for (int j = 0; j < 10; j++)
      if (t[j] < 0) {
        Rule r = t;
        for (int i = 0; i < 10; i++)
          if (i != edit)
            r[i] -= t[j];
        r[10] += t[j] * Box::budget;
        push_back(r);
      }
  }
  void tidy() {
    sort(begin(), end());
    erase(unique(begin(), end()), end());
  }
  bool apply(Box &b, bool &change) const {
    for (auto &t : *this) {
      Z fee = t[10];
      for (int j = 0; j < 10; j++)
        fee += t[j] * (t[j] < 0 ? b.hi[j] : b.lo[j]);
      if (fee > 0)
        return false;
      for (int j = 0; j < 10; j++)
        if (-fee < abs(t[j]) * (b.hi[j] - b.lo[j])) {
          change = true;
          if (t[j] < 0)
            b.lo[j] = b.hi[j] + fee / (-t[j]);
          else
            b.hi[j] = b.lo[j] - fee / t[j];
        }
    }
    return true;
  }
};
using Stack = vector<const Rules *>;
bool narrow(Box &b, const Stack &eq) {
  bool change = true;
  while (change) {
    change = false;
    int paid = accumulate(b.lo.begin(), b.lo.end(), 0);
    if (paid > Box::budget)
      return false;
    for (int j = 0; j < 10; j++)
      b.hi[j] = min(b.hi[j], b.lo[j] + Box::budget - paid);
    for (auto r : eq)
      if (!r->apply(b, change))
        return false;
  }
  return true;
}
using Path = vector<int>;
Row cost(const Path &p, int law) {
  int m = 0;
  Row r{};
  for (auto i : p) {
    for (int j = 0; j < 12; j++)
      r[j] += rows[law][m][i][j];
    m |= 1 << i;
  }
  for (int j = 0; j < 12; j++)
    r[j] += rows[law][m][10][j];
  return r;
}
struct Case {
  Row price;
  Box bounds;
  Rules rules;
  int id;
  bool init(Path p, int law, int side) {
    bounds.hi.fill(Box::budget);
    bounds.hi[edit] = 0;
    price = cost(p, law);
    bool full = price[0] != price[1];
    assert(price[0] >= price[1]);
    // side=-1 requires the same prefix before insertion for both parities.
    auto compare = [&](Path q) {
      auto alt = cost(q, law);
      for (int s = 0; s < 2; s++)
        if (side < 0 || side == s)
          rules.compare(price, alt, s, side >= 0,
                        side >= 0 && full && alt[0] == alt[1]);
    };
    for (int i = 0; i < (int)p.size(); ++i) {
      auto q = p;
      q.erase(q.begin() + i);
      compare(q);
      for (int j = 0; j < (int)p.size(); ++j)
        if (j != i) {
          auto u = q;
          u.insert(u.begin() + j, p[i]);
          compare(u);
        }
      compare(Path(p.begin(), p.begin() + i));
    }
    for (int i = 0; i < 10; i++)
      if (find(p.begin(), p.end(), i) == p.end()) {
        auto q = p;
        q.push_back(i);
        compare(q);
      }
    rules.tidy();
    return narrow(bounds, {&rules});
  }
};
long long work[10];
set<Point> found;
int cap;
bool visit(Box b, const Stack &eq) {
  if (++work[5] > cap)
    return false;
  if (!narrow(b, eq))
    return true;
  int w = 0, k = -1;
  for (int i = 0; i < 10; i++)
    if (b.hi[i] - b.lo[i] > w)
      k = i, w = b.hi[i] - b.lo[i];
  if (k == -1) {
    ++work[6];
    copy(b.lo.begin(), b.lo.end(), weights);
    weights[edit] = 1;
    if (!excess(1))
      return true;
    ++work[7];
    weights[edit] = 0;
    if (excess(1) || excess(0))
      return true;
    ++work[8];
    weights[edit] = 1;
    if (excess(0))
      found.insert(b.lo);
    return true;
  }
  Box left = b;
  left.hi[k] = b.lo[k] + w / 2;
  b.lo[k] = left.hi[k] + 1;
  return visit(left, eq) && visit(b, eq);
}
int main() {
  cin >> Box::budget >> edit >> cap;
  read();
  // A negative node limit fixes all counts for a positive control.
  Box domain;
  domain.hi.fill(Box::budget);
  if (cap < 0) {
    cap = -cap;
    for (int &x : domain.lo)
      cin >> x;
    domain.hi = domain.lo;
  }
  vector<Case> bank[4];
  for (int i = 0; i < 4; i++) {
    int n;
    cin >> n;
    for (int j = 0; j < n; ++j) {
      int k;
      cin >> k;
      Path p(k);
      for (int &x : p)
        cin >> x;
      Case c;
      c.id = j;
      if (c.init(p, i == 3, i == 2 ? -1 : i != 1))
        bank[i].push_back(move(c));
    }
    cout << bank[i].size() << " ";
  }
  assert(cin);
  cout << endl;
  long long nodes = 0;
  for (auto &p : bank[0])
    for (auto &q : bank[1]) {
      Box b = p.bounds;
      if (!b.intersect(domain))
        continue;
      if (!b.intersect(q.bounds))
        continue;
      Rules pq;
      pq.compare(p.price, q.price, 1, true, 1);
      pq.compare(q.price, p.price, 0, true, 1);
      Stack eq{&pq, &p.rules, &q.rules};
      if (!narrow(b, eq))
        continue;
      ++work[0];
      for (auto &r : bank[2]) {
        Box br = b;
        if (!br.intersect(r.bounds))
          continue;
        Rules links;
        for (int s = 0; s < 2; s++) {
          auto &x = s ? p : q;
          links.compare(r.price, x.price, s, false);
          links.compare(x.price, r.price, s, true);
        }
        Stack all{&links, &r.rules, &pq, &p.rules, &q.rules};
        if (!narrow(br, all))
          continue;
        ++work[1];
        for (auto &t : bank[3]) {
          ++work[2];
          Box z = br;
          if (!z.intersect(t.bounds))
            continue;
          ++work[3];
          all.push_back(&t.rules);
          if (narrow(z, all)) {
            ++work[4];
            work[5] = 0;
            if (!visit(z, all)) {
              cout << 0 << " " << p.id << " " << q.id << " " << r.id << " "
                   << t.id << endl;
              ++work[9];
            }
            nodes += work[5];
          }
          all.pop_back();
        }
      }
    }
  for (auto &x : found) {
    cout << "1";
    for (auto i : x)
      cout << " " << i;
    cout << endl;
  }
  work[5] = nodes;
  for (auto i : work)
    cout << i << " ";
  cout << endl;
}
