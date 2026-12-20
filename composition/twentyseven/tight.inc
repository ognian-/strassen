// Add the budget inequality times the absolute value of each negative
// coefficient. The implication is exact for all nonnegative integer counts.
void strengthen(Case &a, int limit) {
  vector<Row> more;
  for (auto &d : a.eq) {
    vector<Z> gains;
    for (int i : idx)
      if (d[i] < 0)
        gains.push_back(-d[i]);
    sort(gains.begin(), gains.end());
    gains.erase(unique(gains.begin(), gains.end()), gains.end());
    for (Z g : gains) {
      Row r = d;
      for (int i : idx)
        r[i] += g;
      r[0] -= g * (limit - 1);
      more.push_back(r);
    }
  }
  a.eq.insert(a.eq.end(), more.begin(), more.end());
}
