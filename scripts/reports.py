from pathlib import Path
from os import environ
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Preformatted, PageBreak

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports"
OUT.mkdir(exist_ok=True)
for font, file in (("Main","DejaVuSans"),("Bold","DejaVuSans-Bold"),("Mono","DejaVuSansMono")):
    pdfmetrics.registerFont(TTFont(font, "/usr/share/fonts/truetype/dejavu/"+file+".ttf"))
styles = getSampleStyleSheet()
def p(t,kind="body"):
    size,leading,font,color = {"body":(10,15,"Main","#203246"),"h":(15,21,"Bold","#12675F"),"title":(23,29,"Bold","#153B57"),"label":(9,14,"Bold","#12675F")}[kind]
    return Paragraph(escape(t),ParagraphStyle(kind,fontName=font,fontSize=size,leading=leading,textColor=colors.HexColor(color),spaceAfter=9,wordWrap="CJK"))
def code(t):
    return Preformatted(escape(t),ParagraphStyle("code",fontName="Mono",fontSize=7.1,leading=10,textColor=colors.HexColor("#183D54"),spaceAfter=9),maxLineLength=100)
live = environ.get("VERIFIED_RUN")
repo = environ.get("GITHUB_REPOSITORY","")
sha = environ.get("GITHUB_SHA","")
tag = f"ghcr.io/{repo.lower()}:sha-{sha}" if live else "ghcr.io/OWNER/REPOSITORY:sha-COMMIT"
def link(title,url):
    return Paragraph('<link color="#006B62" href="'+escape(url)+'">'+escape(title)+'</link>',ParagraphStyle("link",fontName="Main",fontSize=10,leading=15,spaceAfter=7))
def footer(c,d):
    c.setFont("Main",8);c.setFillColor(colors.HexColor("#597281"))
    c.drawString(43,27,"SHIPMENT BATCHES  /  ТЕХНОЛОГИЧЕСКИЙ КОНВЕЙЕР")
    c.drawRightString(A4[0]-43,27,str(d.page))
for n in (1,2):
    filename = ("01-GitHub-Actions" if n==1 else "02-Docker-GHCR") + ("" if live else "-draft")+".pdf"
    title = "Автоматическая сборка Java" if n==1 else "Сборка и публикация контейнера"
    flow=[p(f"ДОМАШНЕЕ ЗАДАНИЕ 0{n}   /   SKILLFACTORY","label"),p(title,"title"),
          p("Shipment Batches — утилита комплектовщика. По числу товаров и вместимости она определяет число коробок и остаток в последней. Например, для 17 товаров и вместимости 6 ответ: cartons=3 full=2 remainder=5."),
          p("Результат проверки","h")]
    if live:
        flow += [p("Этот отчёт создан job reports только после завершения verify и image. Обе проверки прошли на указанной ниже ревизии."),link("Открыть исходники проверенной версии",f"https://github.com/{repo}/tree/{sha}"),link("Открыть журнал и артефакты GitHub Actions",live),p(f"Ревизия: {sha}")]
    else:
        flow += [p("Черновик до публикации. Локально проверен JAR: 10/10 CLI-сценариев на OpenJDK 21, исходники и байткод уровня 17. Запуск Maven, сборка контейнера, публикация и удалённый прогон этим черновиком не подтверждаются. После успешного push в main скачайте финальные PDF из Artifacts → skillfactory-pdf-reports.")]
    if n==1:
        flow += [p("Как проходит сборка","h"),p("На push в любую ветку и на pull request job verify получает код через checkout и ставит Temurin 17 через setup-java. Ключ Maven-кэша зависит от pom.xml: при повторной сборке совпадающий кэш позволяет использовать уже скачанные зависимости."),p("Maven clean package создаёт исполняемый target/shipment-batches.jar. Проверки обращаются только к публичному интерфейсу: запускают java -jar и сверяют stdout, stderr и код возврата. Проверяются точное и неполное заполнение, ноль, максимум long, неверное число аргументов, отрицательный ввод, нулевая вместимость, дробь и переполнение."),p("Если все проверки успешны, upload-artifact сохраняет shipment-batches-jar. Артефакт доступен на странице прогона и запускается без Maven:"),code("java -jar shipment-batches.jar 17 6\n# cartons=3 full=2 remainder=5")]
    else:
        flow += [p("Два этапа вместо одного","h"),p("Maven и JDK компилируют приложение на этапе build. В конечный образ копируется только JAR: там остаются JRE и команда запуска от пользователя 10001, но не исходники и не Maven."),p("Как образ попадает в реестр","h"),p("После verify только push в main разрешает job image использовать packages:write. Она строит образ из Dockerfile, сверяет вывод контейнера, входит в GHCR с временным GitHub-токеном и публикует тег sha-<полный SHA>. Затем удаляет локальный тег, скачивает образ и заново сверяет ответ. Pull request не публикует ничего."),p("Скачивание и проверка","h"),p("Тег образа: "+tag),code('docker pull "$IMAGE"\ndocker run --rm "$IMAGE" 17 6\n# cartons=3 full=2 remainder=5'),p("В переменную IMAGE подставьте тег выше. Для анонимного скачивания пакет должен быть публичным; видимость пакета проверяется отдельно."),p("Dockerfile","h"),code((ROOT/"Dockerfile").read_text())]
    flow += [PageBreak(),p("Приложение  /  ci-cd.yml","h"),code((ROOT/".github/workflows/ci-cd.yml").read_text())]
    SimpleDocTemplate(str(OUT/filename),pagesize=A4,leftMargin=43,rightMargin=43,topMargin=40,bottomMargin=45,title=title).build(flow,onFirstPage=footer,onLaterPages=footer)
