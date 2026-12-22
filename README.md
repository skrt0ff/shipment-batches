# Shipment Batches
CLI для комплектации отправления: количество товаров и вместимость коробки → количество коробок, полных коробок и остаток товаров в неполной коробке. Ввод — два десятичных целых числа от 0 до Long.MAX_VALUE; вместимость строго положительная. Без округления и без сложения больших входных чисел. Некорректный ввод → stderr и код 2.

## Локальная проверка
Требуются Java 17+, Maven 3.9+, Python 3 и Docker для контейнерной проверки.

    mvn -B -ntp clean package
    python3 tests/smoke.py target/shipment-batches.jar
    java -jar target/shipment-batches.jar 17 6
    docker build -t shipment-batches:local .
    docker run --rm shipment-batches:local 17 6

Ожидаемый stdout: cartons=3 full=2 remainder=5.

## CI и публикация
Workflow .github/workflows/ci-cd.yml проверяет каждый push и pull request, использует Maven cache и публикует JAR в Artifacts прогона. Job image выполняется только после verify при push в main, собирает и проверяет образ локально на runner, затем публикует в GHCR и повторно запускает скачанный образ. PR не получает права на публикацию. Используется временный GITHUB_TOKEN, сторонние токены не требуются. Полный адрес с тегом конкретного коммита указан в Summary зелёного прогона. Для внешней проверки необходим публичный доступ к пакету в GHCR.

    docker pull ghcr.io/OWNER/REPOSITORY:sha-COMMIT
    docker run --rm ghcr.io/OWNER/REPOSITORY:sha-COMMIT 17 6

Замените OWNER/REPOSITORY и COMMIT значениями из Summary. OWNER/REPOSITORY в нижнем регистре. Итоговый образ содержит только JRE и JAR, процессы контейнера работают не от root.

## Отчёты
После успешных verify и image третья job reports генерирует два PDF с реальными ссылками на репозиторий, ревизию, Actions и тег. Скачайте skillfactory-pdf-reports в Artifacts. Перед сдачей проверьте публичную видимость репозитория и пакета: публикация GHCR не делает приватный пакет публичным автоматически. При необходимости переключите видимость конкретного учебного пакета в его настройках. Локальный запуск скрипта без VERIFIED_RUN формирует только черновики без заявления об успешной публикации.
