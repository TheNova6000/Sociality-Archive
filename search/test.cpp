// Small checks with answers worked out by hand. Run after every change.
#include <iostream>

#include "engine.hpp"

static int failed = 0;
static void check(bool ok, int line) {
    if (ok) return;
    failed++;
    std::cout << "FAILED at line " << line << "\n";
}
#define CHECK(...) check((__VA_ARGS__), __LINE__)

static std::string postfix(const std::string& q) {
    std::string out;
    try {
        for (auto& t : toPostfix(tokenise(q, true))) out += (out.empty() ? "" : " ") + t;
    } catch (const std::runtime_error&) {
        return "error";
    }
    return out;
}

int main() {
    CHECK(postfix("a or b and c") == "a b c and or");
    CHECK(postfix("(a or b) and c") == "a b or c and");
    CHECK(postfix("a b") == "a b and");
    CHECK(postfix("a not b") == "a b not and");
    CHECK(postfix("not not a") == "a not not");
    CHECK(postfix("not a or b") == "a not b or");
    CHECK(postfix("a (b or c) d") == "a b c or and d and");
    for (auto bad : {"", "and", "a and", "or a", "(a", "a)", "()", "not", "a and or b"}) CHECK(postfix(bad) == "error");

    CHECK(both({1, 3, 5}, {3, 4, 5}) == Ids{3, 5});
    CHECK(either({1, 3}, {2, 3, 9}) == Ids{1, 2, 3, 9});
    CHECK(without({1, 2, 3}, {2}) == Ids{1, 3});
    CHECK(both({}, {1}).empty() && either({}, {}).empty() && without({1}, {}) == Ids{1});

    TopK top(3);
    for (int i = 0; i < 10; i++) top.add({double(i * 7 % 10), i});
    auto best = top.sorted();
    CHECK(best.size() == 3 && best[0].score == 9 && best[1].score == 8 && best[2].score == 7);
    TopK tie(2);
    for (int id : {5, 1, 3}) tie.add({1.0, id});
    best = tie.sorted();
    CHECK(best[0].id == 1 && best[1].id == 3);

    DateTree tree;  // dates in order: a plain tree would be 1,000 high
    for (int i = 0; i < 1000; i++) tree.add(std::to_string(10000 + i), i);
    CHECK(tree.height() <= 14);  // AVL limit: about 1.44 x log2(1000)
    CHECK(tree.range("10010", "10012") == Ids{10, 11, 12});
    CHECK(tree.range("2", "1").empty());

    Engine e;
    e.add("2026-12-18", "Flood in Hyderabad", "");
    e.add("2026-12-19", "Flood in Warangal", "Hyderabad sends help");
    e.add("2026-12-20", "KTR's Flood remark", "");
    e.add("", "Flood, no date", "");
    auto ids = [&](const std::string& q, const std::string& from = "", const std::string& to = "") {
        Ids out;
        for (auto& h : e.search(q, 10, from, to).best) out.push_back(h.id);
        return out;
    };
    CHECK(ids("flood hyderabad") == Ids{0, 1});  // the title match comes first
    CHECK(ids("warangal not hyderabad").empty());
    CHECK(ids("KTR") == Ids{2});
    CHECK(ids("hyderabad", "2026-12-19") == Ids{1});
    CHECK(ids("flood", "2026-12-18", "2026-12-18") == Ids{0});
    CHECK(ids("nothinghere").empty());
    CHECK(e.search("flood", 2).total == 4 && e.search("flood", 2).best.size() == 2);
    std::cout << (failed ? "SOME CHECKS FAILED\n" : "all C++ checks passed\n");
    return failed ? 1 : 0;
}
