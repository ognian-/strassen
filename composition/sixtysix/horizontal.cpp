int main() {
  for (int i = 0; i < 7; i++)
    for (int j = i + 1; j < 7; j++) {
      Five f;
      int k = 0;
      for (int l = 0; l < 7; l++)
        if (l != i && l != j)
          f[k++] = l;
      sub.push_back(f);
    }
  for (int diff : {2, 3, 1, 5, 4})
    for (auto i : sub)
      for (auto j : sub)
        if (i < j && inner_product(i.begin(), i.end(), j.begin(), 0, plus<>(),
                                   not_equal_to<>()) == diff)
          aligns.push_back({i, j});
  string type;
  array<int, 7> vals;
  long long trials = 0, suc = 0, passed = 0;
  while (cin >> type) {
    for (int &u : vals)
      cin >> u;
    if (type != "M")
      continue;
    for (int i = 0; i < 7; i++)
      v[i] = {vals[i] / 32, vals[i] % 32};
    bool ok = true;
    for (auto i : sub) {
      bool line = true;
      for (int j : i)
        for (int k : i)
          if (det(v[j] - v[i[0]], v[k] - v[i[0]]))
            line = false;
      if (line)
        ok = false;
    }
    if (!ok)
      continue;
    trials++;
    do {
      if (lexicographical_compare(vals.begin(), vals.end(), vals.rbegin(),
                                  vals.rend()))
        continue;
      for (int i = 0; i < 7; i++)
        v[i] = {vals[i] / 32, vals[i] % 32};
      passed++;
      if (pass()) {
        for (auto v : vals)
          cout << v << " ";
        cout << endl;
        suc++;
        break;
      }
    } while (next_permutation(vals.begin(), vals.end()));
  }
  cerr << trials << " " << passed << " " << suc << endl;
}
