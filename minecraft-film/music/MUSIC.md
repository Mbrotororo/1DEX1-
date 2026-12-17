# Музыка фильма

Фильм без слов, поэтому историю несёт музыка. Вся музыка **боевая и без
слов**: оркестр, барабаны, медь, струнные. Хора и вокала нет. Каждый трек
можно легально ставить в монетизированное видео на YouTube.

Скачать всё одной командой:

```bash
python tools/fetch_music.py      # кладёт треки в music/tracks/
```

## Откуда музыка

| Источник | Лицензия | Что нужно сделать |
|---|---|---|
| **Kevin MacLeod**, [incompetech.com](https://incompetech.com) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | указать автора в описании ролика (текст ниже). Монетизация разрешена: так написано в [FAQ автора](https://incompetech.com/music/royalty-free/faq.html) |
| **OpenGameArt**, треки с лицензией CC0 | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | ничего, указывать автора не обязательно (но приятно) |

Музыку Minecraft (C418, Lena Raine) и треки популярных исполнителей **не
используем**: YouTube по Content ID сразу отдаёт доход их владельцам или
блокирует видео.

## Треки по сценам

| Время | Сцена | Трек | Длина | Какой |
|---|---|---|---|---|
| 00:00–01:05 | 0 Легенда | Rynos Theme | 3:06 | начинается тихо и разгоняется в большой оркестр |
| 01:05–01:20 | 0 Легенда: белые глаза в лесу | Dangerous | 0:58 | нарастание и резкий удар в конце |
| 01:20–01:35 | Название | Strength of the Titans | 1:02 | короткий и мощный: барабаны и медь |
| 01:35–02:10 | 1 Утро в замке, сарай | Heroic Age | 1:37 | бодрый героический марш |
| 02:10–03:00 | 1 Тренировочный двор, спарринг | Medieval Battle (RandomMind, CC0) | 1:19 | средневековый боевой: барабаны и струнные |
| 03:00–03:15 | 1 Командор и меч в бочке | Heroic Age (продолжение) | | |
| 02:45–03:20 | 1 Сарай с топором | Clenched Teeth | 1:31 | литавры и струнные «бьются» друг с другом |
| 03:20–03:50 | 1 Погоня за пирогом | Mistake the Getaway | 2:03 | погоня: валторны и ударная установка |
| 03:50–04:50 | 2 Башня яйца | Impending Boom | 2:37 | напряжение, как перед взрывом |
| 04:50–05:10 | 2 Луна краснеет | Gustav Sting | 0:18 | короткий удар-акцент |
| 05:10–06:40 | 3 Сбор злодеев | Black Vortex | 2:50 | тёмный, медленный, потом быстрый и яростный |
| 06:40–07:10 | 3 Сэр Грей — предатель | Evil March | 1:11 | злой марш |
| 07:10–08:10 | 4 Кровавая луна | Colossus | 4:31 | нарастающее напряжение перед боем |
| 08:10–09:40 | 5 Осада | Five Armies | 2:36 | большая битва, медь |
| 09:40–11:10 | 5 Осада: 1DEX1 берёт топор | Stoneworld Battle | 3:54 | «киношная» битва, с 2:00 самое мощное |
| 11:10–12:20 | 6 Башня | The Descent | 3:12 | давящий ритм без лишней мелодии |
| 12:20–13:50 | 7 Тайные ходы | Movement Proposition | 2:21 | для драк и погонь |
| 13:50–15:20 | 8 Дракон | Full On | 2:36 | взлёт: много частей, в конце парящие валторны |
| 15:20–15:50 | 8 Смерть дракона | Achilles (первые 27 с) | 1:01 | широкое тяжёлое вступление |
| 15:50–18:50 | 9 Один на один | Curse of the Scarab | 5:27 | пять минут сплошной битвы |
| ч.7 0:00–1:38 | 10 Рассвет | Mighty and Meek | 1:40 | фанфары, победа (до конца «На стене») |
| ч.7 1:38–1:44 | Название «ВОИН» в конце | Strength of the Titans (с 0:08) | 1:02 | удар медью на название |
| ч.7 1:44–2:12 | Титры (28 с) | Exciting Trailer | 1:15 | военный марш на малом барабане |
| ч.7 2:14–2:31 | После титров | Power Restored | 1:13 | тяжёлая медь: Херобрин вернётся |

«ч.7» — время от начала части 7 (сцена 10 → после титров, `edit/part7.json`, 150,7 с).

**Запасные треки CC0** (тоже без слов):

| Трек | Автор | Где | Для чего |
|---|---|---|---|
| Boss Battle #2 [Symphonic Metal] | nene | [opengameart.org/node/84428](https://opengameart.org/node/84428) | 9 Один на один, если хочется жёстче (метал с оркестром, без вокала) |
| Battle Theme A | cynicmusic | [opengameart.org/content/battle-theme-a](https://opengameart.org/content/battle-theme-a) | 5 Осада |
| Medieval Battle | RandomMind | [opengameart.org/content/medieval-battle](https://opengameart.org/content/medieval-battle) | **стоит в фильме**: 1 Тренировка (вместо музыки из «Крепости», у которой есть правообладатель) |

## Текст для описания ролика

Скопируй это целиком в описание видео на YouTube:

```
Музыка:
Rynos Theme, Dangerous, Strength of the Titans, Heroic Age,
Clenched Teeth, Mistake the Getaway, Impending Boom, Gustav Sting,
Black Vortex, Evil March, Colossus, Five Armies, Stoneworld Battle,
The Descent, Movement Proposition, Full On, Achilles,
Curse of the Scarab, Mighty and Meek, Exciting Trailer, Power Restored
Kevin MacLeod (incompetech.com)
Licensed under Creative Commons: By Attribution 4.0
https://creativecommons.org/licenses/by/4.0/
Medieval Battle by RandomMind (CC0) — opengameart.org/content/medieval-battle
```

Если какой-то трек убрали из монтажа, его название из списка можно удалить.
Если поставили запасной трек CC0, можно дописать, например:
`Boss Battle #2 [Symphonic Metal] by nene (CC0) — opengameart.org/node/84428`.

## Если YouTube всё-таки прислал претензию

Иногда сторонние компании ошибочно заявляют права на музыку Kevin MacLeod.
Это оспаривается:
1. В YouTube Studio → «Авторские права» → «Оспорить».
2. Выбрать «У меня есть лицензия» и указать: трек Kevin MacLeod, лицензия
   CC BY 4.0, ссылка на страницу трека на incompetech.com.
3. Приложить код ISRC трека: по нему видно, откуда трек
   ([проверка кода на incompetech](https://incompetech.com/music/royalty-free/isrc_to_name.html)).

| Трек | ISRC |
|---|---|
| Rynos Theme | USUAN1600016 |
| Dangerous | USUAN1100414 |
| Strength of the Titans | USUAN1900052 |
| Heroic Age | USUAN1100848 |
| Clenched Teeth | USUAN1100705 |
| Mistake the Getaway | USUAN1100699 |
| Impending Boom | USUAN1100198 |
| Gustav Sting | USUAN1100529 |
| Black Vortex | USUAN1300037 |
| Evil March | USUAN1100727 |
| Colossus | USUAN1100358 |
| Five Armies | USUAN1100875 |
| Stoneworld Battle | USUAN1100352 |
| The Descent | USUAN1200094 |
| Movement Proposition | USUAN1100778 |
| Full On | USUAN1300005 |
| Achilles | USUAN1100463 |
| Curse of the Scarab | USUAN1600014 |
| Mighty and Meek | USUAN1100500 |
| Exciting Trailer | USUAN1100494 |
| Power Restored | USUAN1100107 |

Перед публикацией загрузи видео как **«Доступ по ссылке»** и подожди
несколько часов. Если YouTube нашёл чужую музыку, он покажет это в Studio
ещё до того, как ролик станет публичным.
