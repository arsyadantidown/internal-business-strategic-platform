from app.api.auth.permission_rules import accepted_codes, expand_permissions


def test_view_accepts_view_and_manage():
    assert accepted_codes("portfolio.view") == ["portfolio.view", "portfolio.manage"]


def test_manage_accepts_only_itself():
    assert accepted_codes("portfolio.manage") == ["portfolio.manage"]


def test_view_rule_applies_to_any_module():
    assert accepted_codes("financial.view") == ["financial.view", "financial.manage"]


def test_expand_adds_view_for_each_manage():
    result = expand_permissions(["portfolio.manage", "partnership.manage"])

    assert result == [
        "partnership.manage",
        "partnership.view",
        "portfolio.manage",
        "portfolio.view",
    ]


def test_expand_keeps_existing_sorted_without_duplicates():
    result = expand_permissions(
        ["user.manage", "portfolio.view", "portfolio.manage", "dashboard.view"]
    )

    assert result == [
        "dashboard.view",
        "portfolio.manage",
        "portfolio.view",
        "user.manage",
        "user.view",
    ]
    assert len(result) == len(set(result))


def test_expand_empty():
    assert expand_permissions([]) == []
