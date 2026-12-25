# 2 недели

Android-приложение: 14 дней домашних тренировок, тест в первый и последний день, фото «до» и «после». Работает без интернета, фото не покидают телефон. Android 8.0 и новее.

## Сборка

Нужны JDK 17+ и Android SDK 35.

    ./gradlew :app:testDebugUnitTest     # тесты, снимки экранов в app/build/shots
    ./gradlew :app:assembleRelease       # APK в app/build/outputs/apk/release

Для подписи своим ключом положи рядом `keystore.properties` (в git не попадает):

    storeFile=/путь/two-weeks.jks
    storePassword=...
    keyAlias=twoweeks
    keyPassword=...

Обновление поставится поверх старой версии, только если подписано тем же ключом. Без файла сборка подписывается отладочным ключом.

## Что где

- `Plan.kt`: упражнения, уровни, нагрузка по дням
- `Session.kt`: таймер и шаги тренировки
- `Figure.kt`: анимированный человечек
- `AppState.kt`, `PhotoStore.kt`, `Reminder.kt`: прогресс, фото, напоминание

Шрифты Oswald и Rubik распространяются по лицензии SIL Open Font License 1.1.
