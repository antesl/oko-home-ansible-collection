# roles

Каталог ролей коллекции `oko.home`.

## Как добавить роль

1. Создать каталог `roles/<role_name>/` (snake_case).
2. Минимальный набор файлов роли:

   ```text
   roles/<role_name>/
   ├── README.md          # что делает роль, какие переменные принимает
   ├── defaults/main.yml  # значения по умолчанию (общие, без секретов)
   ├── handlers/main.yml  # обработчики (если нужны)
   ├── meta/main.yml      # galaxy_info: author, description, license, min_ansible_version
   └── tasks/main.yml     # основная логика
   ```

3. Дополнительно (по необходимости): `templates/`, `files/`, `vars/`,
   `molecule/` (сценарий converge + idempotency + verify).
4. Роль должна быть **generic**: без адресов, имён хостов и секретов — всё
   через `defaults/` и `vars`.
5. Прогнать гейты: `yamllint -f parsable .`, `ansible-lint --offline`,
   `python scripts/check-syntax.py`, `python scripts/check-collection.py`
   и molecule-сценарий роли.

## Требования к роли

- Роль включается одним флагом из `host_vars` (фичефлаг в
  `defaults/main.yml`, тип `bool`, значение по умолчанию `false`).
- Роль не содержит ручных `shell`/`command` там, где хватает модулей.
- У каждой роли есть README с описанием входных переменных.

## Список ролей

| Роль | Назначение |
| --- | --- |
| `example` | синтетическая роль-пример: создаёт каталог и рендерит HTML-страницу. Нужна, чтобы CI-пайплайн был зелёным и у molecule был предмет проверки. В продакшн не предназначена. |

Роли появятся в фазе 1 проекта `infra-roles-migration`.
