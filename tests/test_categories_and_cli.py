import pytest

from frontpage_scrap.categories import CATEGORIES, get_category, list_categories
from frontpage_scrap.cli import main


def test_all_four_categories_exist_with_sources():
    assert set(CATEGORIES) == {"tech", "politics", "memes", "youtube"}
    for display, sources in CATEGORIES.values():
        assert display
        assert 2 <= len(sources) <= 4
        for source in sources:
            assert source.name
            assert source.url.startswith("https://")


def test_get_category_is_case_insensitive():
    display, _ = get_category("TeCh")
    assert display == "Tech"


def test_get_category_rejects_unknown():
    with pytest.raises(ValueError, match="Unknown category"):
        get_category("sports")


def test_list_categories_mentions_every_category():
    text = list_categories()
    for key in CATEGORIES:
        assert key in text


def test_cli_sample_is_grouped_by_category(capsys):
    assert main(["--sample"]) == 0
    output = capsys.readouterr().out
    assert "# Frontpage Scrap" in output
    for heading in ("## Tech", "## Politics", "## Memes", "## YouTube"):
        assert heading in output


def test_cli_sample_with_keyword_filter(capsys):
    assert main(["--sample", "-k", "python"]) == 0
    output = capsys.readouterr().out
    assert "Python" in output
    assert "## Memes" not in output


def test_cli_list_categories(capsys):
    assert main(["--list-categories"]) == 0
    assert "tech" in capsys.readouterr().out


def test_cli_requires_a_choice(capsys):
    with pytest.raises(SystemExit):
        main([])


def test_cli_unknown_category_is_a_friendly_error(capsys):
    with pytest.raises(SystemExit):
        main(["--category", "sports"])
    assert "Unknown category" in capsys.readouterr().err
