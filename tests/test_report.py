import pandas as pd
import pytest

from src.report import main


def test_products_view(db_path, capsys):
    assert main(["--db", str(db_path), "--top", "1"]) == 0
    out = capsys.readouterr().out
    assert "Departments by demand" in out
    assert "Banana" in out
    assert "Apple" not in out


def test_leaders_view_shows_one_per_department(db_path, capsys):
    assert main(["--db", str(db_path), "--view", "leaders", "--top", "1"]) == 0
    out = capsys.readouterr().out
    assert "Banana" in out
    assert "Whole Milk" in out
    assert "Apple" not in out


def test_hours_view_puts_busiest_slot_first(db_path, capsys):
    assert main(["--db", str(db_path), "--view", "hours", "--top", "1"]) == 0
    # Sample data: day 1 at 9:00 has the most orders (orders 1 and 6)
    assert capsys.readouterr().out.splitlines()[-1].split()[:3] == ["1", "9", "2"]


def test_out_saves_every_product(db_path, tmp_path):
    out = tmp_path / "products.csv"
    assert main(["--db", str(db_path), "--top", "1", "--out", str(out)]) == 0
    assert len(pd.read_csv(out)) == 6


def test_charts_are_saved_as_png(db_path, tmp_path):
    folder = tmp_path / "new" / "charts"
    assert main(["--db", str(db_path), "--view", "hours", "--charts", str(folder)]) == 0
    files = sorted(folder.iterdir())
    assert [f.name for f in files] == ["departments.png", "orders_by_hour.png", "top_products.png"]
    assert all(f.read_bytes().startswith(b"\x89PNG") for f in files)


def test_missing_database_is_not_created(tmp_path, capsys):
    path = tmp_path / "typo.db"
    assert main(["--db", str(path)]) == 2
    assert "no database" in capsys.readouterr().err
    assert not path.exists()


def test_unknown_department_fails(db_path, capsys):
    assert main(["--db", str(db_path), "--department", "nonexistent"]) == 2
    assert "nonexistent" in capsys.readouterr().err


def test_top_must_be_positive(db_path):
    with pytest.raises(SystemExit):
        main(["--db", str(db_path), "--top", "0"])
