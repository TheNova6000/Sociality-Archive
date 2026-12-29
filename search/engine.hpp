// Inverted index, AND / OR / NOT with brackets, and BM25 ranking.
// Grown from Sri Krishna's original inverted-index program.
#pragma once
#include <cmath>
#include <set>
#include <unordered_map>

#include "structures.hpp"

using Ids = std::vector<int>;  // always sorted, no repeats

// Letters and digits make words; every other ASCII symbol splits them. Other alphabets are kept as they are.
inline std::vector<std::string> tokenise(const std::string& text, bool keepBrackets = false) {
    std::vector<std::string> words;
    std::string word;
    auto finish = [&] {
        if (!word.empty()) words.push_back(word);
        word.clear();
    };
    for (unsigned char c : text) {
        if (c >= 'A' && c <= 'Z') word += static_cast<char>(c + 32);
        else if ((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c >= 128) word += static_cast<char>(c);
        else {
            finish();
            if (keepBrackets && (c == '(' || c == ')')) words.push_back(std::string(1, static_cast<char>(c)));
        }
    }
    finish();
    return words;
}

// Two pointers: both lists are sorted, so each step moves at least one pointer forward. N + M steps.
inline Ids both(const Ids& a, const Ids& b) {
    Ids out;
    for (size_t i = 0, j = 0; i < a.size() && j < b.size();) {
        if (a[i] < b[j]) i++;
        else if (b[j] < a[i]) j++;
        else { out.push_back(a[i]); i++; j++; }
    }
    return out;
}

inline Ids either(const Ids& a, const Ids& b) {
    Ids out;
    size_t i = 0, j = 0;
    while (i < a.size() || j < b.size()) {
        if (j == b.size() || (i < a.size() && a[i] < b[j])) out.push_back(a[i++]);
        else if (i == a.size() || b[j] < a[i]) out.push_back(b[j++]);
        else { out.push_back(a[i]); i++; j++; }
    }
    return out;
}

inline Ids without(const Ids& a, const Ids& b) {
    Ids out;
    size_t j = 0;
    for (int id : a) {
        while (j < b.size() && b[j] < id) j++;
        if (j == b.size() || b[j] != id) out.push_back(id);
    }
    return out;
}

inline int strength(const std::string& op) { return op == "not" ? 3 : op == "and" ? 2 : op == "or" ? 1 : 0; }

// Infix to postfix with a stack: "a or b and c" becomes "a b c and or".
// Two words side by side mean AND.
inline std::vector<std::string> toPostfix(const std::vector<std::string>& tokens) {
    std::vector<std::string> out;
    Stack<std::string> ops;
    bool needWord = true;  // are we waiting for a word or "("?
    auto addOperator = [&](const std::string& op) {
        // "not" comes before its word, so it never pushes out an earlier operator.
        while (op != "not" && !ops.empty() && strength(ops.top()) >= strength(op)) out.push_back(ops.pop());
        ops.push(op);
    };
    for (const std::string& t : tokens) {
        if (t == "and" || t == "or") {
            if (needWord) throw std::runtime_error("a word is missing before '" + t + "'");
            addOperator(t);
            needWord = true;
        } else if (t == ")") {
            if (needWord) throw std::runtime_error("a word is missing before ')'");
            while (!ops.empty() && ops.top() != "(") out.push_back(ops.pop());
            if (ops.empty()) throw std::runtime_error("')' has no matching '('");
            ops.pop();
        } else {  // a word, "(" or "not"
            if (!needWord) addOperator("and");
            if (t == "(") ops.push(t);
            else if (t == "not") addOperator(t);
            else out.push_back(t);
            needWord = t == "(" || t == "not";
        }
    }
    if (needWord) throw std::runtime_error("the search is empty or ends too early");
    while (!ops.empty()) {
        if (ops.top() == "(") throw std::runtime_error("'(' has no matching ')'");
        out.push_back(ops.pop());
    }
    return out;
}

struct Posting {
    int id;
    int title = 0;    // times in the title
    int content = 0;  // times in the excerpt
};

class Engine {
    static constexpr double K1 = 1.2, B = 0.75;
    static constexpr int TITLE = 2;  // a title word counts twice
    std::unordered_map<std::string, std::vector<Posting>> index;
    std::vector<int> lengths;
    double totalLength = 0;
    DateTree dates;
    Ids all;

    Ids find(const std::string& word) const {
        Ids ids;
        auto it = index.find(word);
        if (it != index.end())
            for (const Posting& p : it->second) ids.push_back(p.id);
        return ids;
    }

public:
    struct Result {
        size_t total;
        std::vector<Hit> best;
    };

    size_t size() const { return all.size(); }
    int treeHeight() const { return dates.height(); }

    // Ids are given in order 0, 1, 2..., so every posting list is already sorted.
    int add(const std::string& date, const std::string& title, const std::string& content) {
        int id = static_cast<int>(all.size());
        auto titleWords = tokenise(title), contentWords = tokenise(content);
        auto posting = [&](const std::string& word) -> Posting& {
            auto& list = index[word];
            if (list.empty() || list.back().id != id) list.push_back(Posting{id, 0, 0});
            return list.back();
        };
        for (const auto& w : titleWords) posting(w).title++;
        for (const auto& w : contentWords) posting(w).content++;
        lengths.push_back(static_cast<int>(TITLE * titleWords.size() + contentWords.size()));
        totalLength += lengths.back();
        if (!date.empty()) dates.add(date, id);
        all.push_back(id);
        return id;
    }

    // Read the postfix query: push lists, and let each operator combine the top ones.
    Ids match(const std::vector<std::string>& postfix) const {
        Stack<Ids> lists;
        for (const std::string& t : postfix) {
            if (t == "not") lists.push(without(all, lists.pop()));
            else if (t == "and" || t == "or") {
                Ids b = lists.pop();
                Ids a = lists.pop();
                lists.push(t == "and" ? both(a, b) : either(a, b));
            } else lists.push(find(t));
        }
        return lists.pop();
    }

    // An empty "from" or "to" means no limit on that side.
    Result search(const std::string& query, size_t k = 10, const std::string& from = "", const std::string& to = "") const {
        auto postfix = toPostfix(tokenise(query, true));
        Ids ids = match(postfix);
        if (!from.empty() || !to.empty()) ids = both(ids, dates.range(from, to.empty() ? "~" : to));

        // BM25. Articles without a word get nothing for it.
        std::vector<double> score(ids.size(), 0.0);
        const double n = static_cast<double>(all.size()), average = totalLength / std::max(n, 1.0);
        for (const std::string& word : std::set<std::string>(postfix.begin(), postfix.end())) {
            auto it = index.find(word);
            if (strength(word) > 0 || it == index.end()) continue;
            const auto& list = it->second;
            const double df = static_cast<double>(list.size());
            const double rare = std::log((n - df + 0.5) / (df + 0.5) + 1);
            for (size_t i = 0, j = 0; i < ids.size() && j < list.size();) {
                if (ids[i] < list[j].id) i++;
                else if (list[j].id < ids[i]) j++;
                else {
                    const double f = TITLE * list[j].title + list[j].content;
                    const double length = lengths[static_cast<size_t>(ids[i])] / average;
                    score[i] += rare * f * (K1 + 1) / (f + K1 * (1 - B + B * length));
                    i++;
                    j++;
                }
            }
        }
        TopK best(k);
        for (size_t i = 0; i < ids.size(); i++) best.add({score[i], ids[i]});
        return {ids.size(), best.sorted()};
    }
};
