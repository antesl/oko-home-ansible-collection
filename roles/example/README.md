# oko.home.example

**Синтетическая роль-пример.** Её единственная задача — сделать CI-пайплайн
публичной коллекции зелёным: она даёт molecule-сценарию предмет проверки
(converge + idempotency + verify) и даёт ansible-lint/black/yamllint
непустой вход. Роль **не** предназначена для продакшна и не делает ничего,
кроме создания каталога.

## Что делает

1. Создаёт каталог `example_state_dir` (по умолчанию `/tmp/oko-home-example`)
   с режимом `example_directory_mode` (по умолчанию `0755`).
2. Рендерит `templates/status.html.j2` в `<каталог>/status.html`.
3. Пишет в вывод имя каталога (модуль `debug`).

Операция идемпотентна: повторный прогон не меняет каталог.

## Переменные

| Переменная | По умолчанию | Описание |
| --- | --- | --- |
| `example_state_dir` | `/tmp/oko-home-example` | Путь к создаваемому каталогу |
| `example_directory_mode` | `"0755"` | Режим доступа к каталогу |
| `example_title` | `oko.home.example` | Заголовок страницы-примера |

## Пример вызова

```yaml
- name: Run the synthetic example role
  ansible.builtin.include_role:
    name: oko.home.example
```
