# Contributing

Working rules (branches, commit messages, pull requests, wiki logs) are described in the
[Çalışma Kuralları](https://github.com/eminekibar/sugarcane-disease-classifier/wiki/Calisma-Kurallari)
wiki page.

## Local setup

```bash
uv venv --python 3.12
uv pip install -e ".[tf,dev]"
pre-commit install --hook-type pre-commit --hook-type commit-msg
pytest
```

## Colab / Kaggle

TensorFlow with GPU support is preinstalled there, so only the remaining packages are installed:

```bash
pip install -r requirements.txt
pip install -e . --no-deps
```

## Commit messages

[Conventional Commits](https://www.conventionalcommits.org/): `<type>(<scope>): <summary>`, in English,
imperative mood, lower case, no trailing period. Example: `feat(data): add group-aware split`.
