# Музыка и звуки

## Фоновая музыка

Все песни написал Kevin MacLeod (incompetech.com), лицензия CC BY 4.0: монетизация разрешена, но автора нужно указать в описании видео. Слов и хора нет. Под репликами музыка становится тише. Сами файлы в git не лежат.

| № | Сцена | Время | Песня |
|---|---|---|---|
| 1 | Звонок | 0:00 | Unseen Horrors |
| 2 | Двое: машина, коридор | 0:50 | Crypto |
| 3 | Двое: Хозяин в ванной | 1:20 | The Dread |
| 4 | Город гаснет | 2:05 | Grave Blow |
| 5 | Папка | 2:20 | Lightless Dawn |
| 6 | Сбор крестоносцев | 3:05 | Virtutes Instrumenti |
| 7 | Двери лифта открываются | 4:05 | Local Forecast - Elevator |
| 8 | Штурм | 4:10 | Crusade |
| 9 | Последняя страница | 5:25 | Heartbreaking |
| 10 | Крыша: бой | 5:55 | Satiate |
| 11 | «Всё поровну, брат» | 6:40 | Despair and Triumph |
| 12 | Кладбище | 7:05 | Rains Will Fall |
| 13 | Титры и шкаф 668 | 7:35 | Darkest Child |

Вставить в описание видео:

```
Music by Kevin MacLeod (incompetech.com)
Licensed under Creative Commons: By Attribution 4.0
https://creativecommons.org/licenses/by/4.0/
Unseen Horrors, Crypto, The Dread, Grave Blow, Lightless Dawn, Virtutes Instrumenti, Local Forecast - Elevator, Crusade, Heartbreaking, Satiate, Despair and Triumph, Rains Will Fall, Darkest Child
```

## Звуки

Все эффекты собраны только из звуков Minecraft. Рецепты лежат в `zvuk.py`, там 33 звука: пистолеты, дробовики, перезарядка, божий меч, щит, четыре демона, телефон, лифт, лампы, гроза.

`python zvuk.py ПАПКА` собирает их в wav. Чего нет на диске, скрипт сам скачивает с серверов Mojang. Звуки игры в git не кладём.
