// Insert all classes with exactly the pair {3,4} nonzero.  The 02
// convention used elsewhere is obtained by a permutation of the axes.
vector<uint8_t> face_menus(const vector<int> &ordered) {
  vector<uint8_t> missed(9765625);
  auto mark = [&](W r) {
    int code = 0;
    for (int i = 0; i < 5; i++)
      for (int j = i + 1; j < 5; j++)
        for (int k = j + 1; k < 5; k++) {
          int x = !!(r & bit(sig[i][j][k])), y = !!(r & bit(sig[j][i][k])),
              z = !!(r & bit(sig[k][i][j]));
          assert((x + y + z) % 2 == 0);
          code = 5 * code + (!x && !y ? 4 : !x ? 1 : !y ? 2 : 3);
        }
    missed[code] = 1;
  };
  for (W r : ordered)
    mark(r);
  vector<array<int, 32>> perms;
  for (int j = 0; j < 2; j++)
    for (int t = 0; t < 32; t++) {
      array<int, 32> f;
      for (int v = 0; v < 32; v++)
        f[v] = t ^ (j && (((v >> 3) ^ (v >> 4)) & 1) ? v ^ 24 : v);
      perms.push_back(f);
    }
  auto canon = [&](W a, const vector<int> &group, vector<int> &next) {
    next.clear();
    for (int j : group) {
      W u = a, r = 0;
      while (u) {
        r |= bit(perms[j][countr_zero(u)]);
        u &= u - 1;
      }
      if (r < a)
        return false;
      if (r == a)
        next.push_back(j);
    }
    return true;
  };
  vector<int> whole(64), g, h, k;
  iota(whole.begin(), whole.end(), 0);
  W square = bit(0) | bit(8) | bit(16) | bit(24);
  vector<W> opt[3];
  for (int i = 0; i < 3; i++) {
    opt[i] = all[i];
    opt[i].insert(opt[i].begin(), 0);
  }
  map<W, vector<W>> finish_face;
  finish_face[0].push_back(square);
  for (W a : all[3])
    finish_face[derivative(a)].push_back(a ^ square);
  vector<W> codes;
  vector<uint8_t> present(1 << 20);
  auto add = [&](W r) {
    int u = 0;
    for (int i = 0; i < 5; i++)
      for (int j = i + 1; j < 5; j++)
        for (int l = j + 1; l < 5; l++)
          u = 4 * u + 2 * !!(r & bit(sig[i][j][l])) + !!(r & bit(sig[j][i][l]));
    if (!present[u]) {
      present[u] = 1;
      codes.push_back(r);
    }
  };
  long long count = 0;
  for (W a : opt[0]) {
    int A = weight(a);
    if (3 * A > 28)
      break;
    if (!canon(a, whole, g))
      continue;
    for (W b : opt[1]) {
      int B = weight(b);
      if (B < A)
        continue;
      if (A + 2 * B > 28)
        break;
      if (!canon(b, g, h))
        continue;
      for (W c : opt[2]) {
        int C = weight(c);
        if (C < B)
          continue;
        if (A + B + C > 28)
          break;
        if ((a & b & c) || (h.size() > 1 && !canon(c, h, k)))
          continue;
        W v = a ^ b ^ c, doubles = (a & b) | (b & c) | (a & c);
        auto it = finish_face.find(derivative(v));
        if (it == finish_face.end())
          continue;
        for (W d : it->second) {
          if (d & doubles)
            continue;
          W e = v ^ d;
          if (A + B + C + weight(d) + weight(e) > 32)
            continue;
          W todo = a | b | c | d | e;
          List edges = {a, b, c, d, e};
          int x = countr_zero(todo), prev = -1;
          while (todo & bit(x)) {
            todo ^= bit(x);
            int i = 0;
            while (i == prev || !(edges[i] & bit(x)))
              i++;
            prev = i;
            x ^= bit(i);
          }
          if (todo)
            continue;
          count++;
          W z = 0;
          for (int i = 0; i < 5; i++)
            z |= signature(i, edges[i]);
          add(z);
        }
      }
    }
  }
  auto initial = codes.size();
  for (size_t n = 0; n < codes.size(); n++) {
    W r = codes[n];
    for (int f : {0, 1, 3}) {
      auto ex = [f](int i) { return i == f ? f + 1 : i == f + 1 ? f : i; };
      W p = 0;
      for (int i = 0; i < 5; i++)
        for (int j = 0; j < 5; j++)
          for (int l = j + 1; l < 5; l++)
            if (i != j && i != l && (r & bit(sig[i][j][l])))
              p |= bit(sig[ex(i)][ex(j)][ex(l)]);
      add(p);
    }
    for (int i = 0; i < 3; i++)
      add(r ^ bit(sig[3][i][4]) ^ bit(sig[4][i][3]));
    if (r)
      mark(r); // the affine-indicator audit checks the zero fibre
  }
  cout << count << " " << initial << " " << codes.size() << "\n";
  return missed;
}
