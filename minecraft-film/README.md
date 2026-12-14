# Minecraft-фильм 1DEX1 (Blender)

Вторая анимация канала: фильм примерно на 20 минут, делается в Blender.

| Файл | Что внутри |
|---|---|
| `ANALYSIS.md` | разбор роликов-примеров: удары, лица, анимация, карта, свет, камера |
| `ANIMATIONS.md` | точные анимации Minecraft (удар, ходьба, урон, смерть, щит, лук) в градусах и кадрах для Blender |
| `tools/fetch_minecraft_assets.py` | качает с серверов Mojang все PNG оружия, брони, мобов, блоков, частиц ударов и звуки |
| `SCENARIO.md` | сценарий (пишется) |

## Текстуры и звуки

```bash
python tools/fetch_minecraft_assets.py
```

Скрипт можно запустить и прямо в Blender: вкладка Scripting → Open → Run Script.
Появится папка `minecraft_assets/` с разделами (`01_weapons`, `04_armor_icons`,
`08_hit_effects` и т.д.), увеличенными копиями оружия и брони в `_big/` и
страницей `catalog.html` со всеми картинками.

В репозитории самих текстур нет: это ассеты Mojang, а репозиторий публичный.
Папка `minecraft_assets/` добавлена в `.gitignore`.
