// Inserted at the start of the inherited Board::visit after counting cells.
    if (w != 7) return;
    auto &R = counts[w];
    R.stage[0] += mul;
    if (__builtin_popcount(v) < m && n > 4) return;
    int mask[6]{};
    for (int i=0;i<n;i++) {
      if (!(u & (1<<i))) {
        for (int j=1;j<m;j++)
          if (t[i][b[j]].a != t[i][b[0]].a) return;
        continue;
      }
      for (int j=0;j<m;j++)
        if ((v & (1<<j)) && !t[i][b[j]].invert) mask[i] |= (1<<j);
      for (int j=0;j<i;j++)
        if ((mask[i] & mask[j]) && mask[i]!=mask[j]) return;
    }
    for (int j=0;j<m;j++) if (!(v & (1<<j)))
      for (int i=1;i<n;i++) if (t[i][b[j]].b != t[0][b[j]].b) return;
    R.stage[4] += mul;
