# parking-simulator

`parking-simulator` - симулятор для проверки общего сценария системы
автоматизации парковки.

На первом этапе симулятор работает напрямую с in-memory сервисом
`parking-backend`. HTTP-режим появится позже, когда API будет стабилизирован.

## Что сейчас есть

- Загрузка схемы из `parking-core`.
- Имитация приезда машин.
- Запрос места через `parking-backend`.
- Имитация CV-события: камера подтверждает, что место занято.
- Проверка ситуации, когда мест больше нет.
- Освобождение места через ручное изменение статуса.

## Структура

```text
parking-simulator/
  parking_simulator/
    simulator.py
  scripts/
    smoke_check.py
  pyproject.toml
  README.md
```

## Быстрая проверка

Из папки `parking-simulator`:

```powershell
py -3.13 -B scripts\smoke_check.py
```

Ожидаемый результат:

```text
schema_loaded=demo-parking-1
assignments=3
failed=['vehicle-4']
assigned_spots=['A1', 'A2', 'B1']
smoke_check=ok
```

Smoke-check использует соседние модули:

```text
../parking-core
../parking-backend
```

## Важное ограничение

Симулятор пока не моделирует физическое движение машины по времени. Он проверяет
главную цепочку MVP:

```text
машина приехала -> backend выбрал место -> место зарезервировано ->
CV подтвердил занятость -> статус стал occupied
```
