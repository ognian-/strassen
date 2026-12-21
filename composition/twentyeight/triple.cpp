// Compare the two post-edit winners and a shared pre-edit winner against
// every order represented in this price range. Recheck all masks on exit.
#include "compact.cpp"
#include <numeric>
using Box = array<int, 10>;
int budget;
long long visits, seen, fulls, oldok;
Row readbill() {
  int n, m = 0;
  cin >> n;
  Row r{};
  for (int j = 0; j <= n; j++) {
    int i = 10;
    if (j < n)
      cin >> i;
    for (int a = 0; a < 12; a++)
      r[a] += rows[0][m][i][a];
    m |= 1 << i;
  }
  return r;
}
vector<Row> pool, pre;
vector<pair<Row, Row>> post;
vector<Row> eq;
void add(Row a, Row b, int side, int ins, int strict = 0) {
  Row r{};
  r[0] = a[side] - b[side] + ins * (a[edit + 2] - b[edit + 2]) + strict;
  for (int i = 0; i < 10; i++)
    if (i != edit)
      r[i + 2] = a[i + 2] - b[i + 2];
  eq.push_back(r);
}
bool propagate(Box &lo, Box &hi) {
  bool change = true;
  while (change) {
    change = false;
    int paid = accumulate(lo.begin(), lo.end(), 0);
    if (paid > budget)
      return false;
    for (int i = 0; i < 10; i++) {
      hi[i] = min(hi[i], budget - paid + lo[i]);
      if (hi[i] < lo[i])
        return false;
    }
    for (auto &r : eq) {
      Z fee = r[0];
      for (int i = 0; i < 10; i++)
        fee += r[i + 2] * (r[i + 2] < 0 ? hi[i] : lo[i]);
      if (fee > 0)
        return false;
      for (int i = 0; i < 10; i++) {
        Z a = r[i + 2];
        if (!a)
          continue;
        if (-fee < abs(a) * (hi[i] - lo[i])) {
          change = true;
          if (a > 0)
            hi[i] = lo[i] - fee / a;
          else
            lo[i] = hi[i] - fee / a;
        }
      }
    }
  }
  return true;
}
bool visit(Box lo, Box hi, int cap) {
  if (++visits > cap)
    return false;
  if (!propagate(lo, hi))
    return true;
  int i = max_element(hi.begin(), hi.end(),
                      [&](const int &a, const int &b) {
                        return a - lo[&a - hi.data()] < b - lo[&b - hi.data()];
                      }) -
          hi.begin();
  if (hi[i] == lo[i]) {
    ++seen;
    copy(lo.begin(), lo.end(), weights);
    weights[edit] = 1;
    if (!excess(1))
      return true;
    ++fulls;
    weights[edit] = 0;
    if (excess(1))
      return true;
    ++oldok;
    if (excess(0))
      return true;
    weights[edit] = 1;
    if (excess(0)) {
      cout << "-1 ";
      for (auto x : lo)
        cout << x << " ";
      cout << endl;
    }
    return true;
  }
  int mid = (lo[i] + hi[i]) / 2;
  Box a = hi;
  a[i] = mid;
  if (!visit(lo, a, cap))
    return false;
  lo[i] = mid + 1;
  return visit(lo, hi, cap);
}
int main() {
  int k, m, n, cap;
  cin >> budget >> edit >> cap;
  read();
  cin >> k >> m >> n;
  while (k--)
    pool.push_back(readbill());
  while (m--)
    pre.push_back(readbill());
  while (n--) {
    auto p = readbill(), q = readbill();
    post.emplace_back(p, q);
  }
  assert(cin);
  int i = 0;
  for (auto &[p, q] : post) {
    Box x{}, y{};
    y.fill(budget);
    y[edit] = 0;
    eq.clear();
    add(p, q, 1, 1, 1);
    add(q, p, 0, 1, 1);
    for (auto &r : pool) {
      add(p, r, 1, 1);
      add(q, r, 0, 1);
    }
    int size = eq.size(), j = 0;
    if (propagate(x, y)) {
      for (auto &r : pre) {
        eq.resize(size);
        auto lo = x, hi = y;
        add(r, p, 1, 0);
        add(r, q, 0, 0);
        add(p, r, 1, 1);
        add(q, r, 0, 1);
        visits = 0;
        if (propagate(lo, hi)) {
          for (auto &t : pool) {
            add(r, t, 0, 0);
            add(r, t, 1, 0);
          }
          if (!visit(lo, hi, cap))
            cout << i << " " << j << endl;
        }
        ++j;
      }
    }
    ++i;
  }
  cout << "-2 " << seen << " " << fulls << " " << oldok << endl;
}
