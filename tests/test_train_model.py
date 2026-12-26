from src import train_model as model
from sklearn.linear_model import Ridge


def test_load_data_valid(tmp_path, monkeypatch):
    monkeypatch.setattr(model, "DATA_PATH", tmp_path / "clean.csv")
    df = model.load_data()
    assert len(df) == 6620
    assert set(model.FEATURES + ["Company_Group", model.TARGET]) <= set(df)
    assert df[model.TARGET].min() > 0


def test_build_preprocessor():
    assert model.make_pipeline(Ridge())["preprocess"].transformers[0][2] == [
        "City",
        "Role_Family",
        "Experience_Band",
    ]
