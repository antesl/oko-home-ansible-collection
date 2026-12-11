# oko.home

Публичная Ansible-коллекция с generic-ролями для домашней инфраструктуры.

- FQCN коллекции: `oko.home` (`namespace: oko`, `name: home`)
- Лицензия: MIT (см. [LICENSE](LICENSE))
- Версия: 0.1.0

## Что это

Коллекция содержит переиспользуемые роли и плейбуки-примеры, которые не
привязаны к конкретной локации, хосту или адресу. Всё, что можно
параметризовать, — параметризовано; роли не содержат ни адресов, ни имён
хостов, ни секретов.

> **Публичный репозиторий создан.** Адрес
> `https://github.com/antesl/oko-home-ansible-collection` подтверждён: репозиторий
> создан владельцем (изначально — с дефисом на конце, затем переименован), и
> он совпадает со значением `repository` в `galaxy.yml`. Публикация в Galaxy
> пока невозможна: namespace `oko` на Galaxy не заведён, поэтому до его
> регистрации коллекция ставится из git-репозитория или из локально собранного
> тарболла (`ansible-galaxy collection build`).

## Граница с приватным репозиторием

Здесь лежат **только общие роли**. Приватный репозиторий `oko-home` остаётся
местом для всего, что связано с конкретной инфраструктурой:

| В публичной коллекции `oko.home` | В приватном репозитории `oko-home` |
| --- | --- |
| роли, шаблоны ролей, molecule-сценарии | инвентарь (`inventory/`, `hosts/`) |
| generic-переменные и их `defaults/` | `group_vars/`, `host_vars/`, vault |
| playbook-примеры без адресов | плейбуки локаций (apartment, dacha) |
| документация и соглашения | скилы с реальными адресами и портами |
| CI-гейты (yamllint, ansible-lint, molecule) | `scripts/`, `docs/plans/`, OpenSpec |

Никакие приватные данные (адреса, имена ВМ, домены, ключи, пароли) не должны
попадать в эту коллекцию — она публичная.

## Как использовать

Добавьте коллекцию в `requirements.yml` вашего приватного плейбука, закрепив
тег (а не ветку):

```yaml
---
collections:
  - name: oko.home
    source: https://github.com/antesl/oko-home-ansible-collection.git
    type: git
    version: v0.1.0
```

Установка:

```bash
ansible-galaxy collection install -r requirements.yml
```

Роли вызываются по FQCN:

```yaml
- name: Configure base layer
  ansible.builtin.include_role:
    name: oko.home.base
```

## Как обновлять

1. Правки ролей идут **сюда**, в публичную коллекцию: PR → ревью → гейты →
   merge → тег.
2. Приватный репозиторий `oko-home` **закрепляет** версию коллекции: в его
   `requirements.yml` обновляется пин на тег, и только после этого приватный
   плейбук локации использует новую версию роли.

Иными словами: правка роли сначала появляется публично, приватный репозиторий
её подхватывает.

## Состав

- `roles/` — роли коллекции (см. [roles/README.md](roles/README.md))
- `playbooks/` — playbook-примеры (см. [playbooks/README.md](playbooks/README.md))
- `docs/` — схема ролей, соглашения, примеры (см. [docs/README.md](docs/README.md))
- `.github/workflows/` — CI-гейты публичного репозитория (см. [.github/workflows/README.md](.github/workflows/README.md))

## CI

Гейты публичного репозитория: yamllint → ansible-lint → black/jinjalint →
syntax-check всех ролей и плейбуков → molecule (роль-пример) → проверка на
приватные данные. Описание шагов, пинов и локального запуска — в
[`.github/workflows/README.md`](.github/workflows/README.md).

## Сборка локально

```bash
ansible-galaxy collection build --output-path /tmp/oko-build .
ansible-galaxy collection install /tmp/oko-build/oko-home-0.1.0.tar.gz -p /tmp/oko-install
ansible-galaxy collection list -p /tmp/oko-install
```

## Авторы

`galaxy.yml`: `authors: ["antesl <ateslenko+github@gmail.com>"]` — значение
взято из git-конфига приватного репозитория. Владелец может переопределить
`authors` в `galaxy.yml` перед публикацией в Galaxy.
