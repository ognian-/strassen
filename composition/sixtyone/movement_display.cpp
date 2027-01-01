// The same public game as LX, split after one advice bit. A posted and B
// actual credit are enforced in BOTH branches even after the disclosure.
#define main previous_main
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#include "../sixty/movement_display.cpp"
#pragma GCC diagnostic pop
#undef main
namespace advice {
struct Cost {
  Z fit = INF, actual = INF;
  bool operator==(const Cost &) const = default;
};
Cost add(Cost x, Z a, Z b) {
  return {min(INF, x.fit + a), min(INF, x.actual + b)};
}
Cost join(Cost x, Cost y, bool all) {
  return all ? Cost{max(x.fit, y.fit), max(x.actual, y.actual)}
             : Cost{min(x.fit, y.fit), min(x.actual, y.actual)};
}
unordered_map<Key, Cost, Hash> solo;
unordered_map<Key, unordered_map<Z, Cost>, Hash> joint;
// For a common node fit becomes only a feasibility flag, actual is
// the exact least B premium subject to the supplied A threshold.
// In a split subtree they are separate minima.
int when;
bool flip;
Z splitFirst(Z a, Z b) { return flip ? b : a; }
Cost ordered(Cost a) { return flip ? Cost{a.actual, a.fit} : a; }
constexpr int BOUGHT = 99, ROUNDED = 100;
bool heard(int i, int h) {
  if (when == BOUGHT)
    return receipt[i][h] != fees[i][h] * MS;
  return when == ROUNDED && (receipt[i][h] + MS / 2) / MS != fees[i][h];
}
Cost clip(Cost p, Z v) { return p.fit > v ? Cost{} : p; }
Cost solve(int i, int r, int g, int c, Z b, Z v, bool split) {
  if (c < 0 || b < 0)
    return {};
  if (i == 9) {
    Cost e = {-bar[i], -bar[i]};
    return split ? e : clip(e, v);
  }
  c = residual[i][c];
  if (b >= c * MS + risk[i][c])
    b = WIDE;
  else if (i >= 6)
    b = *prev(upper_bound(feeset[i].begin(), feeset[i].end(), b));
  Key id{((i * 32 + r) * 3 + g) * 601 + c, b};
  if (!split) {
    Cost p = solve(i, r, g, c, b, 0, true);
    if (p.fit > v)
      return {};
    if (when <= 3 * i)
      return p;
    auto it = joint.find(id);
    if (it != joint.end()) {
      auto j = it->second.find(v);
      if (j != it->second.end())
        return j->second;
    }
  } else {
    auto it = solo.find(id);
    if (it != solo.end())
      return ordered(it->second);
  }
  Cost result, plain, black;
  bool fixed = r >= 10, disabledOnly = fixed && r - 10 == i;
  for (int mask = 0; mask < 4; mask++)
    for (int pending = 0; pending <= (i != 0); pending++) {
      int due = 40 * __builtin_popcount(mask),
          payment = due + pending * fees[i][0];
      Z actual = due * MS + pending * receipt[i][0],
        room = v - splitFirst(payment * MS, actual);
      if (payment > c || actual > b)
        continue;
      bool paid = split || when <= 3 * i + 1 || (pending && heard(i, 0));
      auto response = [&](int next, int forced) {
        Cost all = {-INF, -INF};
        for (int expire = 0; expire <= int(i > 0 && g > 0); expire++) {
          auto choose = [&](int quote, int ask) {
            Cost best;
            bool informed = paid || when <= 3 * i + 2 || (ask && heard(i, 1));
            for (int a = 0; a < 3; a++) {
              if (forced >= 0 && forced != a)
                continue;
              int extra = (a && !(mask & a)) ? 70 : 0;
              int d = extra + ask * fees[i][1];
              Z net = extra * MS + ask * receipt[i][1],
                amount = d * MS + prices[i][0][quote][a];
              Cost loss = ordered({amount, net + prices[i][1][quote][a]});
              auto tail = solve(i + 1, next, g - expire, c - payment - d,
                                b - actual - net, room - loss.fit, informed);
              best = join(best, add(tail, loss.fit, loss.actual), false);
            }
            return informed && !paid ? clip(best, room) : best;
          };
          bool sight = forced == -2 && pending && !expire;
          Cost branch;
          if (forced == -2) {
            branch = choose(0, !sight);
            for (int y = 1; y < 3; y++)
              branch = join(branch, choose(y, !sight), true);
            if (!sight)
              branch = join(branch, choose(3, 0), false);
          } else
            branch = choose(3, 0);
          all = join(all, branch, true);
        }
        all = add(all, splitFirst(payment * MS, actual),
                  splitFirst(actual, payment * MS));
        if (i)
          all = join(all,
                     ordered({(pending ? payment * MS : 0) - bar[i],
                              (pending ? actual : 0) - bar[i]}),
                     true);
        return split ? all : clip(all, v);
      };
      if (!r || (fixed && !disabledOnly))
        result = join(result, response(r, -2), false);
      else if (disabledOnly)
        result = join(result, response(NORMAL, -1), false);
      else if (r == BEFORE) {
        black = join(black, response(NORMAL, -1), false);
        plain = join(plain, response(BEFORE, -2), false);
      } else if (r == PAID) {
        result =
            join(result, join(response(NORMAL, -1), response(PAID, -2), true),
                 false);
      } else
        for (int j = 0; j < 3; j++)
          result =
              join(result,
                   join(response(NORMAL, r - LAG), response(LAG + j, -2), true),
                   false);
    }
  if (r == BEFORE)
    result = join(black, plain, true);
  if (split)
    solo[id] = ordered(result);
  else
    joint[id][v] = result;
  return result;
}
Cost top(int r, Z v, bool split) {
  if (r != 6)
    return solve(0, r, 2, cap, 600 * MS, v, split);
  auto w = top(LAG, v, split);
  for (int j = 1; j < 3; j++)
    w = join(w, top(LAG + j, v, split), false);
  return w;
}
// Display an actual compatible prefix at the date of first conflict.
// Here only the active prepaid and committed games are needed.
// Each cut stores feasibility for A alone, B alone, early and late release.
struct Query {
  int i, r, g, c;
  Z b, v, w;
};
struct Edge {
  int type, value;
};
struct Proof {
  bool a = false, b = false, e = false, l = false;
  vector<Edge> path;
  vector<int> left, right;
  Query next{};
};
int target;
using Options = vector<pair<int, Proof>>;
Proof step(const Options &options, int kind, int date = -2) {
  bool adv = date == -2;
  bool a = adv, b = adv, e = adv, l = adv;
  auto merge = [&](bool x, bool y) { return adv ? x && y : x || y; };
  for (auto &[key, z] : options) {
    a = merge(a, z.a);
    b = merge(b, z.b);
    e = merge(e, z.e);
    l = merge(l, z.l);
  }
  if (!adv && date >= target)
    e = a && b;
  if (!adv && date > target)
    l = a && b;
  Proof p{a, b, e, l};
  if (!e || l)
    return p;
  if (!adv && date == target) {
    p.path.push_back({kind, -1});
    for (auto &[key, z] : options) {
      assert(!z.l && !(z.a && z.b));
      if (z.a)
        p.left.push_back(key);
      if (z.b)
        p.right.push_back(key);
    }
    assert(!p.left.empty() && !p.right.empty());
    return p;
  }
  for (auto &[key, z] : options)
    if (z.e && !z.l) {
      p = z;
      p.a = a;
      p.b = b;
      p.path.insert(p.path.begin(), {kind, key});
      return p;
    }
  abort();
}
decltype(joint) later;
Proof leaf(Query t) {
  auto [i, r, g, c, b, v, w] = t;
  auto p = solve(i, r, g, c, b, 0, true);
  auto works = [&](int d) {
    when = d;
    auto f = solve(i, r, g, c, b, v, false);
    return f.fit <= v && f.actual <= w;
  };
  bool e = works(target);
  joint.swap(later);
  bool l = works(target + 1);
  joint.swap(later);
  return {p.fit <= v, p.actual <= w, e, l, {}, {}, {}, t};
}
Proof day(Query t) {
  auto [i, r, g, c, b, v, w] = t;
  assert(i < 9 && r != BEFORE && r < 6);
  Options orders;
  for (int mask = 0; mask < 4; mask++)
    for (int pending = 0; pending <= (i != 0); pending++) {
      int due = 40 * __builtin_popcount(mask),
          payment = due + pending * fees[i][0];
      Z actual = due * MS + pending * receipt[i][0];
      auto response = [&](int next, int forced) {
        Options expiry;
        for (int exp = 0; exp <= int(i > 0 && g > 0); exp++) {
          auto actions = [&](int quote, int ask) {
            Options choices;
            for (int a = 0; a < 3; a++) {
              if (forced >= 0 && a != forced)
                continue;
              int extra = (a && !(mask & a)) ? 70 : 0;
              int d = payment + extra + ask * fees[i][1];
              Z n = actual + extra * MS + ask * receipt[i][1];
              choices.push_back({a, leaf({i + 1, next, g - exp, c - d, b - n,
                                          v - d * MS - prices[i][0][quote][a],
                                          w - n - prices[i][1][quote][a]})});
            }
            return step(choices, 6, 3 * i + 2);
          };
          bool sight = pending && !exp;
          Options buys;
          if (forced == -2) {
            Options quotes;
            for (int y = 0; y < 3; y++)
              quotes.push_back({y, actions(y, !sight)});
            buys.push_back({int(!sight), step(quotes, 5)});
          }
          if (!sight || forced != -2)
            buys.push_back({0, actions(3, 0)});
          expiry.push_back({exp, step(buys, 4, 3 * i + 1)});
        }
        Options stop = {{0, step(expiry, 3)}};
        if (i) {
          bool a = v >= (pending ? payment * MS : 0) - bar[i],
               u = w >= (pending ? actual : 0) - bar[i];
          stop.push_back({1, {a, u, a && u, a && u}});
        }
        return step(stop, 7);
      };
      for (int j = 0; j < (r >= LAG ? 3 : 1); j++) {
        Options blackouts = {{0, response(r >= LAG ? LAG + j : r, -2)}};
        if (r)
          blackouts.push_back({1, response(NORMAL, r >= LAG ? r - LAG : -1)});
        orders.push_back({100 * mask + 10 * pending + j, step(blackouts, 2)});
      }
    }
  return step(orders, 1, 3 * i);
}
void witness(int r, int f, Cost p) {
  assert(!flip);
  target = f;
  joint.clear();
  later.clear();
  Query t{0, r, 2, cap, 600 * MS, p.fit, p.actual};
  printf("path %d %d", r, target);
  while (true) {
    Proof out;
    if (t.r == 6) {
      Options names;
      for (int j = 0; j < 3; j++) {
        t.r = LAG + j;
        names.push_back({j, day(t)});
      }
      out = step(names, 0, -1);
    } else
      out = day(t);
    assert(out.e && !out.l);
    for (auto &[k, a] : out.path)
      printf(" %d %d", k, a);
    if (!out.left.empty()) {
      printf("\nA %d", r);
      for (int x : out.left)
        printf(" %d", x);
      printf("\nB %d", r);
      for (int x : out.right)
        printf(" %d", x);
      puts("");
      break;
    }
    t = out.next;
  }
}
Z curve[16][28];
Cost known[16];
int rules[] = {0, 1, 2, 3, 4, 5, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18};
void measure(int d) {
  when = d;
  joint.clear();
  for (int i = 0; i < 16; i++) {
    Z &q = curve[i][d];
    if (q != INF)
      continue;
    int a = d, b = d;
    while (a > 0 && curve[i][a] == INF)
      --a;
    while (b < 27 && curve[i][b] == INF)
      ++b;
    if (curve[i][a] == curve[i][b] && curve[i][a] != INF)
      q = curve[i][a];
    else
      q = top(rules[i], known[i].fit, false).actual;
    assert(q >= known[i].actual && q < INF);
  }
}
void bisect(int left, int right) {
  if (left + 1 >= right)
    return;
  int d = (left + right) / 2;
  measure(d);
  bisect(left, d);
  bisect(d, right);
}
void assay() {
  for (int r : {int(NORMAL), int(PAID), LAG + 1}) {
    auto p = solve(8, r, 1, cap, 600 * MS, 0, true);
    printf("last %d %lld %lld", r, p.fit, p.actual);
    for (int d : {24, 25, 26, 27, BOUGHT, ROUNDED}) {
      when = d;
      joint.clear();
      printf(" %lld", solve(8, r, 1, cap, 600 * MS, p.fit, false).actual);
    }
    puts("");
  }
  for (int i = 0; i < 16; i++) {
    known[i] = top(rules[i], 0, true);
    fill(curve[i], curve[i] + 28, INF);
  }
  measure(0);
  measure(27);
  bisect(0, 27);
  for (int i = 0; i < 16; i++) {
    int r = rules[i];
    Cost p = known[i];
    printf("curve %d %lld %lld", r, p.fit, p.actual);
    for (auto z : curve[i])
      printf(" %lld", z);
    puts("");
    fflush(stdout);
    if (i == 2 || i == 6) {
      int f =
          int(upper_bound(curve[i], curve[i] + 28, p.actual) - curve[i]) - 1;
      assert(f >= 0 && f < 27);
      witness(r, f, p);
      for (int d : {BOUGHT, ROUNDED, f, f + 1}) {
        printf("fee %d %d", r, d);
        for (int z : {0, 1}) {
          flip = z;
          when = d;
          joint.clear();
          auto w = top(r, ordered(p).fit, false).actual;
          assert(w >= ordered(p).actual && w < INF);
          if (d < 28)
            assert((w == ordered(p).actual) == (d <= f));
          printf(" %lld", w);
        }
        flip = false;
        puts("");
      }
    }
  }
}
} // namespace advice
int main() {
  assert(scanf("%d", &cap) == 1);
  for (auto &x : bar)
    assert(scanf("%lld", &x) == 1);
  for (int i = 0; i < 9; i++) {
    for (auto &x : fees[i])
      assert(scanf("%d", &x) == 1);
    for (auto &x : receipt[i])
      assert(scanf("%lld", &x) == 1);
    for (auto &table : prices[i])
      for (auto &quote : table)
        for (auto &x : quote)
          assert(scanf("%lld", &x) == 1 && x >= 0);
  }
  feeset[9] = {0};
  residual[9][0] = 0;
  for (int i = 8; i >= 0; i--) {
    bool legal[601] = {};
    for (int q = 0; q < 4; q++) {
      int d = (q & 1 ? fees[i][0] : 0) + (q & 2 ? fees[i][1] : 0);
      Z n = (q & 1 ? receipt[i][0] : 0) + (q & 2 ? receipt[i][1] : 0);
      for (int c = d; c <= cap; c++) {
        risk[i][c] = max(risk[i][c], risk[i + 1][c - d] + n - d * MS);
        if (residual[i + 1][c - d] == c - d)
          for (int e : {0, 40, 70, 80, 110})
            if (c + e <= cap)
              legal[c + e] = true;
      }
      if (i >= 6)
        for (Z x : feeset[i + 1])
          for (Z e : {0, 40, 70, 80, 110}) {
            Z v = x + n + e * MS;
            if (v <= 600 * MS)
              feeset[i].push_back(v);
          }
    }
    sort(feeset[i].begin(), feeset[i].end());
    for (int c = 1; c <= cap; c++)
      residual[i][c] = legal[c] ? c : residual[i][c - 1];
  }
  advice::assay();
}
