# Changelog

Все значимые изменения коллекции `oko.home` фиксируются здесь. Формат
похож на [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/), версии
соответствуют семантической версии коллекции.

## v0.1.0

### Добавлено

- Каркас публичной коллекции `oko.home`: `galaxy.yml`, `LICENSE` (MIT),
  `README.md`, `CHANGELOG.md`, `meta/runtime.yml`.
- Каталоги `roles/`, `playbooks/`, `docs/` с README-заглушками.
- CI публичного репозитория: `.github/workflows/ci.yml` — отдельные job'ы
  `yamllint`, `ansible-lint`, `format (black)`, `format (jinjalint)`,
  `syntax-check`, `molecule`, `no-secrets`.
- Синтетическая роль-пример `oko.home.example` с molecule-сценарием
  (converge + idempotence + verify) на driver `delegated`.
- Гейты `scripts/check-collection.py` (метаданные коллекции + запрет
  приватных данных) и `scripts/check-syntax.py` (синтаксис всех ролей и
  плейбуков).
- Конфиги линтеров: `.yamllint`, `.ansible-lint`, `pyproject.toml`
  (`[tool.black]`), `scripts/jinjalint-config.py`.
