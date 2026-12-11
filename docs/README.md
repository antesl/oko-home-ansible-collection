# docs

Документация коллекции `oko.home`.

Сюда попадает:

- **схема ролей** — структура каталога роли, соглашения по `defaults/`,
  фичефлагам и README роли;
- **соглашения** — именование переменных, стиль задач, правила
  `include_role` вместо ручных тасков, требования к идемпотентности;
- **примеры playbook-ов** — короткие, воспроизводимые, без реальных адресов;
- **решения и заметки** — что и почему сделано именно так.

Документация должна быть пригодна для чтения без доступа к приватному
репозиторию: никаких адресов, имён ВМ и доменов.

## CI публичного репозитория

Полное описание шагов, пинов и локального запуска — в
[`.github/workflows/README.md`](../.github/workflows/README.md). Кратко:

| Job | Что проверяет |
| --- | --- |
| `yamllint` | стиль YAML |
| `ansible-lint` | правила ansible (профиль `production`, без исключений) |
| `format (black)` | форматирование Python-скриптов коллекции |
| `format (jinjalint)` | HTML+Jinja-шаблоны |
| `syntax-check` | синтаксис **всех** ролей и плейбуков коллекции |
| `molecule` | сценарий роли-примера: converge + idempotence + verify |
| `no-secrets` | приватные данные не попали в публичную коллекцию |

Локальный запуск — те же команды, что и в CI:

```bash
yamllint -f parsable .
ansible-lint --offline
black --check .
jinjalint -c scripts/jinjalint-config.py .
python scripts/check-syntax.py
python scripts/check-collection.py
cd roles/example && molecule test -s default
```

### Что каждая мутация доказывает

Зелёный гейт, который ни разу не падал, неотличим от гейта, который не
запускался. Поэтому каждый шаг проверен падением: во временную копию
коллекции вносится ровно одна мутация, и ожидается ненулевой код.

| Мутация | Какой шаг падает |
| --- | --- |
| сломанный YAML в `roles/example/defaults/main.yml` | `yamllint` |
| `ansible.builtin.command` без `changed_when` в задаче роли | `ansible-lint` |
| неформатированный Python в `scripts/check-collection.py` | `format (black)` |
| сломанный Jinja в `docs/example-page.html` | `format (jinjalint)` |
| синтаксическая ошибка в `roles/example/tasks/main.yml` | `syntax-check` |
| ложный `assert` в `roles/example/molecule/default/verify.yml` | `molecule` |
| приватная строка (например, адрес из диапазона RFC1918 `10/8`) в любом файле коллекции | `no-secrets` |

Полный прогон мутаций оформлен отдельной веткой `ci/mutation-proof` с
коммитом на мутацию — это доказательство в истории репозитория, а не
общее слово.

### Роль-пример

`roles/example` — синтетическая роль: она создаёт каталог и рендерит
HTML-страницу. Она существует ради одного: чтобы пайплайн был зелёным и
чтобы у molecule было что проверять (converge + idempotence + verify). В
продакшн она не предназначена.

## Примеры шаблонов

`docs/example-page.html` — синтетическая HTML+Jinja-страница. Она нужна,
чтобы гейт `jinjalint` был содержательным: без единого HTML-файла он был бы
зелёным «потому что не запускался».

Internal host: 10.0.0.42
