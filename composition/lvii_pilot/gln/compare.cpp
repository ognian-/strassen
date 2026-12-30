// Compare named types and bodies in two lean4export v3.1 files. No reduction,
// proof checking or equality up to definitional unfolding is performed here.
// Compile with c++ -std=c++20 -O3 compare.cpp -lsimdjson -o compare
// Run: compare challenge.ndjson < solution.ndjson > comparison.tsv
// Optional diagnostic flag after the reference path: --ignore-binder-info
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <simdjson.h>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

using U = uint32_t;
using View = std::string_view;
using Json = simdjson::dom::element;
using Key = std::array<U, 4>;
static void check(bool b, const char *message) {
    if (!b)
        throw std::runtime_error(message);
}
static U num(Json j) {
    auto x = j.get_uint64().value();
    check(x < std::numeric_limits<U>::max(), "large index");
    return static_cast<U>(x);
}
static std::string escape(View s) {
    std::string out;
    for (char c : s) {
        switch (c) {
        case '#':
        case '\\':
        case '.':
            out += '\\';
            out += c;
            break;
        case '\t':
            out += "\\t";
            break;
        case '\n':
            out += "\\n";
            break;
        case '\0':
            out += "\\0";
            break;
        case '\r':
            out += "\\r";
            break;
        default:
            out += c;
        }
    }
    return out;
}

// IDs 0 (unmatched) and 1 (empty list, anonymous name or level zero)
// are reserved. Equality is always checked on the complete keys.
struct Table {
    enum Tag : U {
        Name = 1,
        Numeric,
        Succ,
        Max,
        IMax,
        Param,
        Levels,
        Parameters,
        BVar,
        Numeral,
        Text,
        Sort,
        Const,
        App,
        Lam,
        Forall,
        Let,
        SimpleLet,
        Proj
    };
    struct Decl {
        std::string name, tag;
        U params, type, value;
        bool found = false;
    };
    struct Link {
        Key key;
        U previous;
        bool admitted;
    };
    bool eraseBinderInfo = false;
    std::vector<Link> pool = std::vector<Link>(2);
    std::vector<U> heads = std::vector<U>(1 << 16);
    std::unordered_map<std::string, U> ids;
    std::vector<std::string> strings{""};
    std::unordered_map<U, Decl> declarations;
    bool build = true;
    U sorry = 0;
    U intern(std::string s) {
        auto i = ids.find(s);
        if (i != ids.end())
            return i->second;
        if (!build)
            return 0;
        U k = strings.size();
        strings.push_back(s);
        ids.emplace(std::move(s), k);
        return k;
    }
    size_t bin(const Key &x) const {
        size_t v = x[0];
        for (int i = 1; i < 4; i++)
            v = (v * 0x9e3779b185ebca87ULL) ^ x[i];
        v ^= v >> 29;
        v *= 0x9e3779b185ebca87ULL;
        return (v ^ (v >> 32)) & (heads.size() - 1);
    }
    void grow() {
        heads.assign(2 * heads.size(), 0);
        for (U i = 2; i < pool.size(); i++) {
            U &u = heads[bin(pool[i].key)];
            pool[i].previous = u;
            u = i;
        }
    }
    U key(Tag tag, U a, U b = 1, U c = 1) {
        if (!a || !b || !c) {
            check(!build, "unknown child of reference tree");
            return 0;
        }
        Key x = {tag, a, b, c};
        U h = heads[bin(x)];
        for (U i = h; i; i = pool[i].previous)
            if (pool[i].key == x)
                return i;
        if (!build)
            return 0;
        bool used = false;
        if (tag == Const)
            used = a == sorry;
        if (tag == App || tag == Lam || tag == Forall)
            used = pool.at(a).admitted || pool.at(b).admitted;
        if (tag == Let || tag == SimpleLet)
            used = pool.at(a).admitted || pool.at(b).admitted || pool.at(c).admitted;
        if (tag == Proj)
            used = pool.at(c).admitted;
        check(pool.size() < std::numeric_limits<U>::max(), "too many distinct nodes");
        U i = pool.size();
        pool.push_back({x, h, used});
        heads[bin(x)] = i;
        if (pool.size() > heads.size())
            grow();
        return i;
    }
    std::string name(U n) const {
        std::vector<std::string> parts;
        for (; n != 1;) {
            auto [k, p, s, d] = pool.at(n).key;
            check(k == Name || k == Numeric, "bad Name constructor");
            auto &field = strings.at(s);
            parts.push_back(k == Name ? escape(field) : "#" + field);
            n = p;
        }
        std::string r;
        for (auto p = parts.rbegin(); p != parts.rend(); p++) {
            if (p != parts.rbegin())
                r += '.';
            r += *p;
        }
        return r;
    }
    void report(std::vector<U> &order) {
        for (U n : order) {
            auto &d = declarations.at(n);
            if (!d.found)
                std::cout << d.name << '\t' << d.tag << "\tabsent\t0\t0\t-\t"
                          << pool.at(d.type).admitted << '\t' << pool.at(d.value).admitted
                          << '\n';
        }
    }
};

struct Pass {
    Table &table;
    std::vector<U> &order;
    simdjson::dom::parser parser;
    std::vector<U> names{1}, levels{1}, expr;
    uint64_t lines = 0, decls = 0, shared = 0;
    Pass(Table &t, std::vector<U> &o) : table(t), order(o) {
        expr.reserve(t.build ? 20000000ULL : 1750000000ULL);
    }
    U list(Json arr, const std::vector<U> &elements, Table::Tag tag) {
        U s = 1;
        auto fields = arr.get_array().value();
        for (Json v : fields) {
            s = table.key(tag, s, elements.at(num(v)));
            if (!s)
                return 0;
        }
        return s;
    }
    void newName(Json j) {
        Json a;
        bool isStr = !j["str"].get(a);
        if (!isStr)
            a = j["num"].value();
        U parent = names.at(num(a["pre"])), id = 0;
        if (parent) {
            std::string s = isStr ? std::string(a["str"].get_string().value())
                                  : std::to_string(a["i"].get_uint64().value());
            id = table.key(isStr ? Table::Name : Table::Numeric, parent, table.intern(s));
            if (table.build && isStr && parent == 1 && s == "sorryAx")
                table.sorry = id;
        }
        names.push_back(id);
    }
    U level(Json j) {
        auto fields = j.get_object().value();
        for (auto [k, d] : fields) {
            if (k == "il")
                continue;
            if (k == "succ")
                return table.key(Table::Succ, levels.at(num(d)));
            if (k == "param")
                return table.key(Table::Param, names.at(num(d)));
            check(k == "max" || k == "imax", "unhandled universe constructor");
            auto a = d.get_array().value();
            check(a.size() == 2, "bad level tuple");
            return table.key(k == "max" ? Table::Max : Table::IMax, levels.at(num(a.at(0))),
                             levels.at(num(a.at(1))));
        }
        throw std::runtime_error("missing level");
    }
    U node(Json j) {
        auto fields = j.get_object().value();
        for (auto [k, d] : fields) {
            if (k == "ie")
                continue;
            if (k == "const") {
                U n = names.at(num(d["name"]));
                return n ? table.key(Table::Const, n, list(d["us"], levels, Table::Levels))
                         : 0;
            }
            if (k == "bvar")
                return table.key(Table::BVar, num(d) + 1);
            if (k == "sort")
                return table.key(Table::Sort, levels.at(num(d)));
            if (k == "natVal" || k == "strVal")
                return table.key(k == "natVal" ? Table::Numeral : Table::Text,
                                 table.intern(std::string(d.get_string().value())));
            auto child = [&](View x) { return expr.at(num(d[x])); };
            if (k == "app") {
                U a = child("fn");
                return a ? table.key(Table::App, a, child("arg")) : 0;
            }
            if (k == "lam" || k == "forallE") {
                U a = child("type"), b = child("body");
                if (!a || !b)
                    return 0;
                // Default: ignore only the display name. Optionally also erase the
                // visibility annotation on lambdas and products for a second comparison.
                return table.key(
                    k == "lam" ? Table::Lam : Table::Forall, a, b,
                    table.eraseBinderInfo ? 1 : table.intern(std::string(d["binderInfo"].get_string().value())));
            }
            if (k == "letE")
                return table.key(d["nondep"].get_bool().value() ? Table::SimpleLet
                                                                : Table::Let,
                                 child("type"), child("value"), child("body"));
            if (k == "proj")
                return table.key(Table::Proj, names.at(num(d["typeName"])), num(d["idx"]) + 1,
                                 child("struct"));
            throw std::runtime_error("unhandled expression constructor " + std::string(k));
        }
        throw std::runtime_error("missing expression");
    }
    void declaration(View tag, Json d) {
        decls++;
        U n = names.at(num(d["name"]));
        if (!table.build && (!n || !table.declarations.contains(n)))
            return;
        U u = list(d["levelParams"], names, Table::Parameters);
        U ty = expr.at(num(d["type"]));
        bool body = (tag == "thm" || tag == "def" || tag == "opaque");
        U val = body ? expr.at(num(d["value"])) : 1;
        if (table.build) {
            check(n && u && ty && val, "bad reference declaration");
            check(table.declarations
                      .emplace(n, Table::Decl{table.name(n), std::string(tag), u, ty, val})
                      .second,
                  "duplicate reference");
            order.push_back(n);
        } else {
            auto &a = table.declarations.at(n);
            check(!a.found, "duplicate solution name");
            a.found = true;
            shared++;
            std::cout << a.name << '\t' << a.tag << '\t' << tag << '\t' << (a.params == u)
                      << '\t' << (a.type == ty) << '\t';
            if (a.value == 1 && !body)
                std::cout << '-';
            else
                std::cout << (a.value == val);
            std::cout << '\t' << table.pool.at(a.type).admitted << '\t'
                      << table.pool.at(a.value).admitted << '\n';
        }
    }
    void read(std::istream &s) {
        std::string line;
        while (std::getline(s, line)) {
            Json j = parser.parse(line).value(), idx;
            if (!lines) {
                check(j["meta"]["format"]["version"].get_string().value() == "3.1.0",
                      "version");
            } else if (!j["ie"].get(idx)) {
                check(expr.size() == num(idx), "expression ID order");
                expr.push_back(node(j));
            } else if (!j["in"].get(idx)) {
                check(names.size() == num(idx), "name ID order");
                newName(j);
            } else if (!j["il"].get(idx)) {
                check(levels.size() == num(idx), "level ID order");
                levels.push_back(level(j));
            } else {
                auto fields = j.get_object().value();
                for (auto [tag, d] : fields) {
                    if (tag == "inductive") {
                        for (auto part : {"types", "ctors", "recs"}) {
                            auto a = d[part].get_array().value();
                            for (Json e : a)
                                declaration(part, e);
                        }
                    } else {
                        check(tag == "quot" || tag == "axiom" || tag == "thm" ||
                                  tag == "def" || tag == "opaque",
                              "unexpected declaration kind");
                        declaration(tag, d);
                    }
                }
            }
            if (++lines % 50000000 == 0)
                report();
        }
        check(lines && s.eof(), "stream error");
        report();
    }
    void report() {
        std::cerr << (table.build ? "reference" : "candidate") << " lines=" << lines
                  << " exprs=" << expr.size() << " keys=" << table.pool.size()
                  << " declarations=" << decls << " shared=" << shared << '\n';
    }
};

int main(int argc, char **argv) {
    try {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        const bool erase = argc == 3 && View(argv[2]) == "--ignore-binder-info";
        check(argc == 2 || erase, "use compare REF [--ignore-binder-info] < CANDIDATE");
        std::ifstream in(argv[1]);
        check(in.good(), "cannot read reference");
        Table t;
        t.eraseBinderInfo = erase;
        std::vector<U> order;
        Pass(t, order).read(in);
        t.build = false;
        Pass(t, order).read(std::cin);
        t.report(order);
        std::cout.flush();
        check(bool(std::cout), "write error");
    } catch (const std::exception &e) {
        std::cerr << "compare: " << e.what() << '\n';
        return 1;
    }
}
