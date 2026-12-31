# Примеры слияния прогресса

Общие тесты для двух реализаций одних и тех же правил: `desktop/src/renderer/sync-merge.js` и
`app/src/main/java/com/pythonacademy/app/data/cloud/ProgressDoc.kt`.

В `merge.json` каждый пример описывает только отличия от пустого документа:
`base` (прошлая синхронизация, `null` — её не было), `local`, `remote` и `expected`.
