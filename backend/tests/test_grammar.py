from app.core.grammar import analyze_grammar, left_factor, parse_grammar, tokenize_input

EXPR_LL = """E  -> T E'
E' -> + T E' | - T E' | ε
T  -> F T'
T' -> * F T' | / F T' | ε
F  -> ( E ) | id | num"""


def test_first_and_follow_known_expression_grammar():
    a = analyze_grammar(EXPR_LL)
    assert a["valid"] is True
    assert a["first"]["E"] == ["(", "id", "num"]
    assert a["first"]["E'"] == ["+", "-", "ε"]
    assert a["first"]["T"] == ["(", "id", "num"]
    assert a["first"]["F"] == ["(", "id", "num"]
    assert a["follow"]["E"] == ["$", ")"]
    assert a["follow"]["E'"] == ["$", ")"]
    assert a["follow"]["T"] == ["$", ")", "+", "-"]
    assert a["follow"]["T'"] == ["$", ")", "+", "-"]
    assert a["follow"]["F"] == ["$", ")", "*", "+", "-", "/"]


def test_nullable_and_epsilon():
    a = analyze_grammar("S -> ( S ) S | ε")
    assert a["nullable"]["S"] is True
    assert a["first"]["S"] == ["(", "ε"]
    assert a["follow"]["S"] == ["$", ")"]


def test_left_recursion_diagnostics():
    direct = analyze_grammar("E -> E + T | T\nT -> id")
    assert any(i["kind"] == "left-recursion" for i in direct["issues"])
    indirect = analyze_grammar("A -> B a | c\nB -> A b | d")
    issue = next(i for i in indirect["issues"] if i["id"] == "indirect-left-recursion")
    assert set(issue["symbols"]) == {"A", "B"}
    assert issue["cycles"] == [["A", "B"]]


def test_left_factoring_transforms_grammar():
    source = "S -> i E t S | i E t S e S | a\nE -> b"
    result = left_factor(source)
    assert result["valid"]
    assert result["changed"]
    assert len(result["transformations"]) == 1
    assert "S' -> ε | e S" in result["text"]
    assert "′" not in result["text"]
    step = result["transformations"][0]
    assert "share the prefix i E t S" in step["explanation"]
    assert step["after"] == result["text"]
    again = left_factor(result["text"])
    assert again["valid"]
    assert again["changed"] is False


def test_unreachable_and_non_productive():
    unreachable = analyze_grammar("S -> a\nA -> b")
    assert any(i["id"] == "unreachable" and "A" in i["symbols"] for i in unreachable["issues"])
    unproductive = analyze_grammar("S -> A\nA -> b A")
    assert any(i["id"] == "non-productive" for i in unproductive["issues"])


def test_grammar_validation_errors():
    bad = analyze_grammar("E T")
    assert bad["valid"] is False
    assert "arrow" in bad["errors"][0]["message"].lower()
    empty = analyze_grammar("")
    assert empty["valid"] is False
    mixed = analyze_grammar("S -> a ε b")
    assert mixed["valid"] is False


def test_start_directive():
    g = parse_grammar("%start B\nA -> a\nB -> b")
    assert g["start"] == "B"


def test_tokenize_input_greedy_and_whitespace():
    g = parse_grammar(EXPR_LL)
    assert tokenize_input(g, "id+id*num")["tokens"] == ["id", "+", "id", "*", "num"]
    assert tokenize_input(g, "id + id")["tokens"] == ["id", "+", "id"]
    bad = tokenize_input(g, "id @ id")
    assert bad["error"]


def test_warns_when_symbols_are_not_separated():
    g = parse_grammar("A -> Aa | Ab | c")
    messages = [w["message"] for w in g["warnings"]]
    assert len(messages) == 2
    assert "'Aa' is read as one terminal symbol" in messages[0]
    assert "write 'A a'" in messages[0]
    assert parse_grammar("A -> A a | A b | c")["warnings"] == []


def test_hidden_left_recursion_is_removed_via_epsilon_elimination():
    from app.core.grammar import eliminate_left_recursion

    for source in ("A -> B A a | c\nB -> b | ε", "S -> N S x | ε\nN -> n | ε", "E -> P Q E + id | id\nP -> p | ε\nQ -> q | ε"):
        result = eliminate_left_recursion(source)
        assert result["valid"] and result["changed"]
        assert result["steps"][0]["kind"] == "epsilon"
        assert not any(i["kind"] == "left-recursion" for i in result["analysis"]["issues"]), source
        assert result["warnings"] == []


def test_epsilon_grammars_without_hidden_recursion_are_untouched():
    from app.core.grammar import eliminate_left_recursion

    result = eliminate_left_recursion("E -> E + T | T\nT -> id | ( E ) | ε")
    assert all(step["kind"] != "epsilon" for step in result["steps"])
    assert "ε" in result["text"]


def test_cyclic_grammar_explains_why_recursion_survives():
    from app.core.grammar import eliminate_left_recursion

    # S => B => C => S consumes no input, so the classic algorithm cannot apply.
    result = eliminate_left_recursion("S -> B | B B B\nA -> c S | ε | c B\nB -> C S | ε\nC -> A S | a A")
    assert result["valid"]
    assert any(i["kind"] == "left-recursion" for i in result["analysis"]["issues"])
    assert len(result["warnings"]) == 1
    assert "cyclic" in result["warnings"][0]


def test_clean_grammar_reports_no_transform_warnings():
    from app.core.grammar import eliminate_left_recursion

    assert eliminate_left_recursion("E -> E + T | T\nT -> T * F | F\nF -> ( E ) | id")["warnings"] == []
