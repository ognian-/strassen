// Costs below contain the fixed R0 count. Column 8 retains the
// R32 insertion. An unfinished path competes strictly on the selected side.
struct Case {
  int side;
  Row full;
  vector<Row> eq;
};
vector<Case> sides[2];
Row tables[2][1024][11];
int law, selected;
void capture(Row total, vector<Row> eq) {
  for (auto &d : eq)
    d[0] = d[1] = d[selected];
  sides[law].push_back({selected, total, eq});
}
