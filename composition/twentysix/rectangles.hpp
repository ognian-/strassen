// Seek the same gain without hand-labelled pairs on all 24 menus.
struct Alteration {
  int fee = 0, i, j, choice;
  vector<int> merge;
  map<int, vector<int>> extra;
};
void trial(const Rules &a) {
  vector<int> t(N), totals(N), ids;
  vector<array<int, P>> colors(N);
  for (int m = 0; m < N; m++) {
    cin >> t[m];
    totals[t[m]]++;
    if (t[m] == m) {
      ids.push_back(m);
      for (int &v : colors[m])
        cin >> v;
    }
  }
  vector<Alteration> hits;
  for (int i = 1; i < P; i++)
    for (int j = 0; j < i; j++) {
      vector<int> need(N), left(N), right(N), allleft(N), allright(N),
          conflict(N);
      for (int r : ids)
        if (colors[r][i] != colors[r][j])
          need[r] = colors[r][i] | colors[r][j];
      for (int m = 0; m < N; m++)
        if (int g = need[t[m]]) {
          for (int k = 0; k < P; k++)
            if (g >> k & 1) {
              left[m] |= a[m].one >> (2 * k) & 3;
              right[m] |= a[m].two >> (2 * k) & 3;
            }
          allleft[t[m]] |= left[m];
          allright[t[m]] |= right[m];
        }
      for (int r : ids)
        conflict[r] = allleft[r] & allright[r];
      for (int p = 0; p < 4; p++) {
        vector<int> ok(N, 1), sat(N), live(N);
        for (int m = N - 1; m >= 0; --m) {
          int r = t[m];
          if (!need[r])
            continue;
          if (conflict[r] & ((p & left[m]) | (~p & right[m])))
            ok[m] = 0;
          for (int b = 1; b < N && ok[m]; b *= 2)
            if (!(m & b))
              ok[m] &= ok[m | b];
          sat[r] += ok[m];
        }
        Alteration trial{0, i, j, p, {}, {}};
        for (int r : ids)
          if (need[r] && totals[r] == sat[r])
            trial.merge.push_back(r);
        if (trial.merge.empty())
          continue;
        // Only the reachable part of a partial sink must be retained.
        for (int m = 0; m < N; m++) {
          int r = t[m];
          if (!need[r])
            continue;
          if (totals[r] == sat[r])
            live[m] = 1;
          else if (live[m])
            trial.extra[r].push_back(m);
          if (!live[m])
            continue;
          assert(ok[m]);
          for (int b = 1; b < N; b *= 2)
            live[m | b] = 1;
        }
        trial.fee = int(trial.merge.size()) - int(trial.extra.size());
        if (trial.fee > 0)
          hits.push_back(move(trial));
      }
    }
  stable_sort(hits.begin(), hits.end(),
              [](auto &x, auto &y) { return x.fee > y.fee; });
  vector<int> used(N);
  int total = 0;
  cout << hits.size();
  for (auto &h : hits) {
    auto join = [&](int r) { return colors[r][h.i] | colors[r][h.j]; };
    if (any_of(h.merge.begin(), h.merge.end(),
               [&](int r) { return join(r) & used[r]; }))
      continue;
    for (int r : h.merge)
      used[r] |= join(r);
    total += h.fee;
    cout << " " << h.i << " " << h.j << " " << h.choice << " " << h.fee << " "
         << h.merge.size();
    for (int r : h.merge)
      cout << " " << r;
    cout << " " << h.extra.size();
    for (auto &[r, l] : h.extra) {
      cout << " " << r << " " << join(r) << " " << l.size();
      for (int k : l)
        cout << " " << k;
    }
  }
  cout << " -1 " << total << "\n";
}
