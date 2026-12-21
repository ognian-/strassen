// All subsets contained in the prefix must pass. Test each one
// just when the last of its members is appended.
array<int, 7> b{};
long long attempts[8]{}, passed[8]{};
vector<int> output;
auto append = [&](int i, int x) {
  b[i] = x;
  attempts[i]++;
  for (int size = 1; size <= i + 1; size++)
    for (int r : masks[size])
      if ((r >> i) == 1 && fail(b, r))
        return false;
  passed[i]++;
  return true;
};
int depth;
cin >> depth;
auto fixed = 7 - depth;
for (int d : masks[depth]) {
  int n = 0;
  for (int x = 1; x < 128; x *= 2)
    if (!(d & x)) {
      if (!append(n, x))
        break;
      ++n;
    }
  if (n != fixed)
    continue;
  auto dfs = [&](auto &self, int i, int limit) -> void {
    if (i == 7) {
      output.push_back(d);
      for (int j = fixed; j < 7; j++)
        output.push_back(b[j]);
      return;
    }
    for (int x = 1; x < limit; x++)
      if (x & (x - 1)) {
        bool independent = true;
        for (int h = 0; h < (1 << (i - fixed)); h++) {
          int y = x;
          for (int j = fixed; j < i; j++)
            if (h >> (j - fixed) & 1)
              y ^= b[j];
          if (!(y & d)) {
            independent = false;
            break;
          }
        }
        if (independent && append(i, x))
          self(self, i + 1, x);
      }
  };
  dfs(dfs, fixed, 128);
}
cout << m;
for (int i = 0; i < 7; i++)
  cout << " " << attempts[i] << " " << passed[i] << " " << tested[i + 1];
for (int x : output)
  cout << " " << x;
cout << endl;
