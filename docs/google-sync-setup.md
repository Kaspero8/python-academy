# Как включить вход через Google

Это делается один раз. Нужен обычный аккаунт Google, платить и привязывать карту не надо. Пока шаги не пройдены, приложение для компьютера работает без синхронизации, а кнопка входа на телефоне показывает, что сборка не зарегистрирована.

Названия в Google Cloud ниже даны по-английски. Если консоль открылась на русском, язык меняется в настройках аккаунта Google.

## 1. Страница приложения

Google просит адрес сайта и политику конфиденциальности. Обе страницы лежат в папке `docs`, их нужно включить:

1. Откройте [настройки Pages](https://github.com/Kaspero8/python-academy/settings/pages).
2. Source: **Deploy from a branch**, Branch: **main**, папка **/docs**, затем **Save**.
3. Через пару минут должна открыться страница <https://kaspero8.github.io/python-academy/privacy.html>.

## 2. Проект в Google Cloud

1. Откройте [создание проекта](https://console.cloud.google.com/projectcreate), назовите его `Python Academy` и нажмите **Create**. Дальше следите, чтобы сверху был выбран этот проект.
2. Откройте [Google Drive API](https://console.cloud.google.com/apis/library/drive.googleapis.com) и нажмите **Enable**.

## 3. Окно входа

1. Откройте [Google Auth Platform](https://console.cloud.google.com/auth/overview) и нажмите **Get started**.
2. App name: `Python Academy`, User support email: ваша почта, Audience: **External**, Contact: ваша почта. Почту поддержки увидят те, кто входит в приложение.
3. На странице [Branding](https://console.cloud.google.com/auth/branding) заполните:
   - Application home page: `https://kaspero8.github.io/python-academy/`
   - Privacy policy link: `https://kaspero8.github.io/python-academy/privacy.html`
   - Authorized domains: `kaspero8.github.io`

   Логотип не загружайте: с ним Google потребует отдельную проверку.
4. На странице [Data Access](https://console.cloud.google.com/auth/scopes) нажмите **Add or remove scopes**, внизу вставьте `https://www.googleapis.com/auth/drive.appdata`, затем **Add to table**, **Update** и **Save**.
5. На странице [Audience](https://console.cloud.google.com/auth/audience) нажмите **Publish app**. Статус должен стать **In production**.

Последний пункт важен. В статусе **Testing** войти могут только люди из списка Test users, и вход слетает каждые 7 дней. Если кнопка **Publish app** неактивна, добавьте себя в Test users: синхронизация заработает, но раз в неделю придётся входить заново.

## 4. Ключи для телефона и компьютера

Оба ключа создаются на странице [Clients](https://console.cloud.google.com/auth/clients) кнопкой **Create client**. Они должны быть в одном проекте, иначе у телефона и компьютера будут разные папки на Диске.

Телефон. Application type: **Android**.

- Package name: `com.pythonacademy.app`
- SHA-1: `A9:36:4C:75:41:E7:5E:C7:88:75:80:D7:21:B1:FE:E3:E9:71:5D:67`

Копировать ничего не нужно: Google узнаёт приложение по имени пакета и подписи.

Компьютер. Application type: **Desktop app**, имя любое. Google покажет Client ID и Client secret, они нужны в следующем шаге.

## 5. Ключ компьютера в GitHub

Откройте [секреты репозитория](https://github.com/Kaspero8/python-academy/settings/secrets/actions) и кнопкой **New repository secret** добавьте два:

- `PA_GOOGLE_CLIENT_ID`: Client ID
- `PA_GOOGLE_CLIENT_SECRET`: Client secret

Затем пересоберите версию для компьютера уже с ключом: на странице [Actions](https://github.com/Kaspero8/python-academy/actions/workflows/desktop.yml) откройте последний запуск для main и нажмите **Re-run all jobs**. Файлы в релизе заменятся на сборку со входом через Google.

## Для разработчика

- Клиент для компьютера попадает в сборку через `desktop/scripts/build-renderer.mjs`. Локально задайте те же две переменные окружения перед `npm run build`. Google считает этот secret несекретным для приложений на компьютере, вход защищает PKCE. В репозиторий его всё равно не кладём.
- Отладочная сборка Android подписана другим ключом. Чтобы проверять вход в ней, создайте ещё один клиент Android с SHA-1 отладочного ключа.
- Правила слияния: `desktop/src/renderer/sync-merge.js` и `app/src/main/java/com/pythonacademy/app/data/cloud/ProgressDoc.kt`, общие примеры в `tools/sync-fixtures`.
