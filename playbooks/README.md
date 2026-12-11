# playbooks

Playbook-примеры коллекции `oko.home`.

Назначение каталога — показать, **как** вызываются роли коллекции, без
привязки к конкретной инфраструктуре:

```yaml
---
- name: Example playbook
  hosts: localhost
  gather_facts: true
  roles:
    - role: oko.home.base
      when: base_role | default(false) | bool
```

Правила:

- playbook-примеры не содержат инвентаря с реальными хостами и адресами;
- плейбуки локаций (apartment, dacha) живут в приватном репозитории
  `oko-home` и в публичную коллекцию не попадают;
- каждый playbook проверяется `ansible-playbook --syntax-check`.

Сейчас каталог пуст: playbook-примеры появятся вместе с ролями.
