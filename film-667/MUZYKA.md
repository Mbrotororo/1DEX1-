# Музыка и звуки

## Фоновая музыка

Все песни написал Kevin MacLeod (incompetech.com), лицензия CC BY 4.0: монетизация разрешена, но автора нужно указать в описании видео. Слов и хора нет. Под репликами музыка становится тише. Сами файлы в git не лежат.

| № | Сцена | Время | Песня |
|---|---|---|---|
| 1 | Звонок | 0:00 | Unseen Horrors |
| 2 | Двое: машина, коридор | 0:53 | Crypto |
| 3 | Двое: Хозяин в ванной | 1:31 | The Dread |
| 4 | Город гаснет | 2:17 | Grave Blow |
| 5 | Папка | 2:39 | Lightless Dawn |
| 6 | Сбор крестоносцев | 3:20 | Virtutes Instrumenti |
| 7 | Вход в FBI, темнота | 3:59 | The Dread |
| 8 | Двери лифта открываются | 4:39 | Local Forecast - Elevator |
| 9 | Штурм | 4:44 | Crusade |
| 10 | Хозяин уходит из огня | 5:25 | Unseen Horrors |
| 11 | Последняя страница | 5:38 | Heartbreaking |
| 12 | Крыша: бой | 6:09 | Satiate |
| 13 | «Всё поровну, брат», рассвет | 6:59 | Despair and Triumph |
| 14 | Кладбище | 7:39 | Rains Will Fall |
| 15 | Титры | 8:16 | Darkest Child |

Вставить в описание видео:

```
Music by Kevin MacLeod (incompetech.com)
Licensed under Creative Commons: By Attribution 4.0
https://creativecommons.org/licenses/by/4.0/
Unseen Horrors, Crypto, The Dread, Grave Blow, Lightless Dawn, Virtutes Instrumenti, Local Forecast - Elevator, Crusade, Heartbreaking, Satiate, Despair and Triumph, Rains Will Fall, Darkest Child
```

## Звуки

Все эффекты собраны только из звуков Minecraft. Рецепты лежат в `zvuk.py`, там 130 звуков: пистолеты, дробовики, перезарядка, божий меч, щит, четыре демона, телефон, лифт, лампы, гроза.

`python zvuk.py ПАПКА` собирает их в wav. Чего нет на диске, скрипт сам скачивает с серверов Mojang. Звуки игры в git не кладём.

## Сведение и голоса

`python mix.py zvuk.wav --music music --voice golosa` собирает звук всего фильма: эффекты по меткам сцен, фон мест, музыку. Недостающую музыку скрипт сам скачает с incompetech.com.

Голоса кладём в папку `golosa`. Номер реплики стоит в начале имени файла: `07.wav`, `07 декс.m4a`. Скрипт обрезает тишину, выравнивает громкость, ставит реплику на место и сам делает голос из трубки, из рации, из шлема и голос демона. Музыка под репликами становится тише.
