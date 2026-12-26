// Suffix scheduling with a symmetric bound on the displacement of
// each original instruction. A solution witnesses its own feasibility.
#pragma once
#include "_smooth.hpp"
using Schedule = array<int, 48>;
struct Shift {
  Program &g;
  Schedule plan;
  int start, reach, work = 0, probes = 0, traversed = 0;
  bool stop_at_floor = false;
  int budget = 1000000000;
  K before[49] = {};
  Mark state;
  Price prefix{};
  unordered_map<K, Entry> nodes;
  Shift(Program &G, const Schedule &a, int cut, int radius)
      : g(G), plan(a), start(cut), reach(radius), state(G.root) {
    for (int j = 0; j < 48; j++) {
      before[j + 1] = before[j] | bit(plan[j]);
      if (j < cut) {
        prefix = prefix + prices(state.h);
        state = g.next(state, plan[j]);
      }
    }
    assert(before[48] == endbit - 1);
  }
  Price best(Mark x, int j) {
    if (j == 48)
      return {};
    if (auto pos = nodes.find(x.m); pos != nodes.end())
      return pos->second.value;
    int a = max(start, j - reach), b = min(48, j + reach + 1);
    K legal = g.record(x).arcs;
    if (work + popcount(legal) > budget) {
      work = budget;
      throw Stop{};
    }
    work += popcount(legal);
    // Each gate creates a live result and consumes at most two values.
    int bound = max(0, x.h - 14);
    bound *= bound;
    // If the earliest deadline is here, the next gate is forced.
    if (j - reach >= start && (x.m & bit(plan[a])))
      b = a + 1;
    Price minimum = infinity;
    int winner = 0;
    for (int i = a; i < b; ++i) {
      int gate = plan[i];
      if (!(x.m & bit(gate)))
        continue;
      ++probes;
      if (!(legal & bit(gate)))
        continue;
      ++traversed;
      Price cost = prices(x.h) + best(g.next(x, gate), j + 1);
      if (cost < minimum) {
        minimum = cost;
        winner = gate;
        if (stop_at_floor && minimum[0] == bound)
          break;
      }
    }
    nodes.emplace(x.m, Entry{minimum, winner});
    return minimum;
  }
  Price run(Schedule &result) {
    Price cost = prefix + best(state, start);
    result = plan;
    K m = state.m;
    for (int j = start; j < 48; j++) {
      int i = nodes.at(m).gate;
      assert(i && (m & bit(i)) && (before[min(48, j + reach + 1)] & bit(i)) &&
             !(before[max(0, j - reach)] & bit(i)));
      result[j] = i;
      m ^= bit(i);
      assert(!(m & before[max(0, j - reach + 1)]));
    }
    assert(!m && cost[0] == g.check(result));
    return cost;
  }
};
