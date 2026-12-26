// Compile after I, P and Pair from fiftythree/wheel.cpp.
// Vertex order is low,high,low,high or low,low,high,high.
struct Hull {
  int mode;
  I j, k;
  Z cut;
  P goal;
  map<pair<int, int>, Z> counts;
  Z peak = 0;
  bool inside(const P &u) const {
    bool first = true, other = (mode == 1);
    for (int i = 0; i < 4; ++i) {
      auto subset = [&](int h) {
        return goal[h].l <= u[i].l && u[i].h <= goal[h].h;
      };
      first &= subset(i);
      other &= subset(i ^ 1);
    }
    return first || other;
  }
  int classify(const P &u) {
    if (inside(u))
      return 1;
    // At vanishing radii the four rim ratios are coupled. The
    // analytic bound in campaign54_metric.md handles this whole box.
    if (mode && max({u[0].h, u[1].h, u[2].h, u[3].h}) <= D / 1024)
      return 6;
    array<Pair, 4> edges = {Pair(u[0], u[1], 1), Pair(u[1], u[2], 1),
                            Pair(u[2], u[3], 1), Pair(u[3], u[0], 1)};
    P weight = {mode ? k : I(1), I(1), mode ? j : I(1), I(1)};
    bool smooth = true;
    P s;
    Z value = 0;
    for (int h = 0; h < 4; h++) {
      auto &b = edges[h];
      s[h] = b.x + edges[(h + 3) % 4].y;
      smooth &= b.smooth;
      if (mode && h == 0) {
        // Negative weight needs a lower rim bound.
        I J = u[0] * (1 - u[1]) + u[1] * (1 - u[0]);
        if (J.h > 0) {
          Z low = (I(b.w.l, b.w.l) * (1 - u[0]) * (1 - u[1]) / I(J.h, J.h)).l;
          b.r.l = low;
          assert(0 <= low && low <= b.r.h);
        }
      }
      value += (weight[h] * b.r).h;
    }
    int y = mode ? 1 : 2, z = 3 - y;
    I X = s[0], Y = s[y], A = s[z], B = s[3];
    Z star = 0;
    // The high spokes are increasing. Each low spoke separately gives
    // a fractional linear term, so a corner maximizes the box value.
    for (Z l : {X.l, X.h})
      for (Z r : {Y.l, Y.h}) {
        Z total = l + r + A.h + B.h;
        if (total) {
          W numerator =
              W(l + r) * (A.h + B.h) * D + W(k.h) * l * r + W(j.h) * A.h * B.h;
          W denominator = W(total) * D;
          if (numerator > 0)
            star = max(star, cast((numerator + denominator - 1) / denominator));
        }
      }
    value += star;
    if (value < cut) {
      peak = max(peak, value);
      return 0;
    }
    I S = X + Y + A + B;
    if (!smooth || S.l < D / 32)
      return -1;
    I denom = S.sq();
    auto lowGrad = [&](I r) {
      return ((A - B).sq() + (4 - j) * A * B + k * r * (r + A + B)) / denom;
    };
    auto highGrad = [&](I r) {
      return ((X + Y).sq() - k * X * Y + j * r * (X + Y + r)) / denom;
    };
    P g;
    g[0] = lowGrad(Y);
    g[y] = lowGrad(X);
    g[z] = highGrad(B);
    g[3] = highGrad(A);
    for (int i : {3, 0, 2, 1}) {
      I a = u[i], f = 0;
      if (a.l < D / 1024)
        continue;
      bool ok = true;
      for (int m : {(i + 3) % 4, (i + 1) % 4}) {
        int h = (i + 1) % 4 == m ? i : m;
        I b = u[m], p = 1 - a * b, L = a * (1 - b) + b * (1 - a);
        if (p.l < D / 1024 || L.l < D / 512) {
          ok = false;
          break;
        }
        I N = (b - a) * (1 - a) - 2 * (a * (1 - b)).sq();
        I t = g[i] * (1 - a - 2 * a * p) + g[m] * (1 - b) +
              weight[h] * (1 - b) * N / L.sq();
        f = f + edges[h].w * t / p;
      }
      if (ok && (f.h < 0 || (f.l > 0 && a.h < D)))
        return 2 + i;
    }
    return -1;
  }
  void walk(P u, int depth = 0) {
    int answer = classify(u);
    if (answer >= 0) {
      counts[{depth, answer}]++;
      return;
    }
    int i = depth % 4;
    I a = u[i];
    Z m = (a.l + a.h) / 2;
    if (m <= a.l) {
      for (I t : u)
        cerr << t.l << ' ' << t.h << '\n';
    }
    assert(m > a.l);
    u[i] = I(a.l, m);
    walk(u, depth + 1);
    u[i] = I(m, a.h);
    walk(u, depth + 1);
  }
  void run() {
    assert(k.l >= -2 * D && k.h <= -D && j.l > 0 && 5 * j.h <= 12 * D);
    assert(cut * 1000 > 2068 * D);
    I t(0, D);
    walk({t, t, t, t});
    cout << mode << ' ' << D << ' ' << cut << ' ' << peak << '\n';
    for (auto [x, n] : counts)
      cout << x.first << ' ' << x.second << ' ' << n << '\n';
    cout << -1 << '\n' << flush;
  }
};
int main() {
  Hull H;
  while (cin >> H.mode >> H.j.l >> H.j.h >> H.k.l >> H.k.h >> H.cut) {
    for (auto &t : H.goal)
      cin >> t.l >> t.h;
    H.run();
    H = Hull{};
  }
}
