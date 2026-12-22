# -*- coding: utf-8 -*-
"""Generate the static per-game "fitxa" pages in CA + ES + EN, plus the 3 hubs.

Output (all committed, regenerate after editing GAMES/UI below):
  jocs/<slug>.html + jocs/index.html          (Catalan, canonical/x-default)
  es/jocs/<slug>.html + es/jocs/index.html    (Spanish)
  en/jocs/<slug>.html + en/jocs/index.html    (English)

Every page: self-canonical + hreflang cluster + LearningResource/Breadcrumb
JSON-LD + language-switcher links. URLs are root-absolute (pages live at
different depths). Kept OUTSIDE games/ so robocopy /MIR never touches it.
SEO Tier C1/C2 — see SEO-UPGRADES.md.
"""
import io, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://robertpotau.github.io"
LANGS = ("ca", "es", "en")

UI = {
    "ca": dict(
        home="← Robert Potau", all_games="🎮 Tots els jocs", crumb_home="Inici", crumb_games="Jocs",
        figcap="Captura del joc — clica-la per jugar-hi", play="Jugar-hi ara ▶",
        what="Què s'hi treballa", feats="Característiques", related="També et pot interessar",
        free="Gratuït", pdf="📄 Fitxa del professor en PDF", fitxa="ℹ️ Fitxa", jugar="Jugar ▶",
        play_wip="🚧 Joc en construcció 🚧", jugar_wip="🚧 En construcció 🚧",
        game_in={"ca": "🗣 Joc en català", "en": "🗣 Joc en anglès"},
        note='🔒 El progrés es desa al navegador. La sincronització de classe opcional està desactivada: cap dada surt del dispositiu. 📱 Hi ha versió APK per a Android disponible sota petició. Fet per <a href="/index.html">Robert Potau</a>, professor de secundària de Tecnologia i Digitalització. © 2026 Robert Potau Nuñez — Tots els drets reservats.',
        foot_home="🏫 Robert Potau — inici", foot_kofi="☕ Suporta el projecte",
    ),
    "es": dict(
        home="← Robert Potau", all_games="🎮 Todos los juegos", crumb_home="Inicio", crumb_games="Juegos",
        figcap="Captura del juego — haz clic para jugar", play="Jugar ahora ▶",
        what="Qué se trabaja", feats="Características", related="También te puede interesar",
        free="Gratis", pdf="📄 Ficha del profesor en PDF", fitxa="ℹ️ Ficha", jugar="Jugar ▶",
        play_wip="🚧 Juego en obras 🚧", jugar_wip="🚧 En obras 🚧",
        game_in={"ca": "🗣 Juego en catalán", "en": "🗣 Juego en inglés"},
        note='🔒 El progreso se guarda en el navegador. La sincronización de clase opcional está desactivada: ningún dato sale del dispositivo. 📱 Hay versión APK para Android disponible bajo petición. Hecho por <a href="/es/index.html">Robert Potau</a>, profesor de secundaria de Tecnología y Digitalización. © 2026 Robert Potau Nuñez — Todos los derechos reservados.',
        foot_home="🏫 Robert Potau — inicio", foot_kofi="☕ Apoya el proyecto",
    ),
    "en": dict(
        home="← Robert Potau", all_games="🎮 All games", crumb_home="Home", crumb_games="Games",
        figcap="Screenshot — click it to play", play="Play now ▶",
        what="What it teaches", feats="Features", related="You may also like",
        free="Free", pdf="📄 Teacher sheet (PDF)", fitxa="ℹ️ Info", jugar="Play ▶",
        play_wip="🚧 Under construction 🚧", jugar_wip="🚧 Under construction 🚧",
        game_in={"ca": "🗣 Game in Catalan", "en": "🗣 Game in English"},
        note='🔒 Progress is stored in the browser. The optional class sync is switched off: no data leaves the device. 📱 An Android APK is available on request. Made by <a href="/en/index.html">Robert Potau</a>, secondary school teacher of Technology. © 2026 Robert Potau Nuñez — All rights reserved.',
        foot_home="🏫 Robert Potau — home", foot_kofi="☕ Support the project",
    ),
}

HUB = {
    "ca": dict(
        title="Jocs educatius gratuïts en català — Primària i ESO",
        meta="12 jocs educatius online gratuïts en català: matemàtiques, ortografia, lectoescriptura, acollida, dibuix tècnic i anglès. Sense registre, sense anuncis, fets per un professor.",
        h1="🎮 Jocs educatius gratuïts en català",
        lead="Dotze jocs per a Primària, ESO i aula d'acollida, fets als vespres per un professor de secundària. Tots funcionen directament al navegador — ordinador, tauleta, mòbil o pissarra digital — sense instal·lar res, sense registre i sense anuncis.",
        p2='Cada joc té la seva fitxa amb tota la informació per al docent: què s\'hi treballa, per a quins cursos és adequat i quins modes de joc inclou. Les demos són gratuïtes per sempre; si un joc t\'estalvia una tarda de feina, pots <a href="https://ko-fi.com/robertpotau" data-goatcounter-click="kofi-hub">convidar-me a un cafè</a>.',
        note='🏫 Vols un joc fet a mida per al teu centre o editorial? <a href="/index.html">Escriu-me</a> — el procés és senzill: definim l\'abast, et faig un prototip i l\'iterem junts.',
        coll_name="Jocs educatius gratuïts en català",
        coll_desc="Col·lecció de jocs educatius online gratuïts en català: matemàtiques, llengua, acollida, dibuix tècnic i anglès. Sense registre i sense anuncis.",
    ),
    "es": dict(
        title="Juegos educativos gratuitos para Primaria y ESO",
        meta="12 juegos educativos online gratuitos: matemáticas, ortografía catalana, lectoescritura, aula de acogida, dibujo técnico e inglés. Sin registro, sin anuncios, hechos por un profesor.",
        h1="🎮 Juegos educativos gratuitos",
        lead="Doce juegos para Primaria, ESO y aula de acogida, hechos por las tardes por un profesor de secundaria de Cataluña. Todos funcionan directamente en el navegador — ordenador, tableta, móvil o pizarra digital — sin instalar nada, sin registro y sin anuncios. La mayoría están en catalán (son para la escuela catalana); los de inglés, en inglés.",
        p2='Cada juego tiene su ficha con toda la información para el docente: qué se trabaja, para qué cursos es adecuado y qué modos de juego incluye. Las demos son gratuitas para siempre; si un juego te ahorra una tarde de trabajo, puedes <a href="https://ko-fi.com/robertpotau" data-goatcounter-click="kofi-hub">invitarme a un café</a>.',
        note='🏫 ¿Quieres un juego a medida para tu centro o editorial? <a href="/es/index.html">Escríbeme</a> — el proceso es sencillo: definimos el alcance, te hago un prototipo y lo iteramos juntos.',
        coll_name="Juegos educativos gratuitos",
        coll_desc="Colección de juegos educativos online gratuitos: matemáticas, lengua, acogida, dibujo técnico e inglés. Sin registro y sin anuncios.",
    ),
    "en": dict(
        title="Free educational games for primary and secondary school",
        meta="11 free online educational games: maths, Catalan spelling, literacy, newcomer classes, technical drawing and English. No sign-up, no ads, made by a teacher.",
        h1="🎮 Free educational games",
        lead="Twelve games for primary school, lower secondary (ESO) and newcomer classes, made in the evenings by a secondary school teacher in Catalonia. They all run right in the browser — computer, tablet, phone or interactive whiteboard — nothing to install, no sign-up, no ads. Most are in Catalan (they were built for Catalan schools); the English-learning ones are in English.",
        p2='Every game has an info page with everything a teacher needs: what it teaches, which ages it suits and which game modes it includes. The demos are free forever; if a game saves you an afternoon of work, you can <a href="https://ko-fi.com/robertpotau" data-goatcounter-click="kofi-hub">buy me a coffee</a>.',
        note='🏫 Want a custom game for your school or publisher? <a href="/en/index.html">Write to me</a> — the process is simple: we define the scope, I build a prototype and we iterate together.',
        coll_name="Free educational games",
        coll_desc="Collection of free online educational games: maths, language, newcomer classes, technical drawing and English. No sign-up and no ads.",
    ),
}

# game_lang = language of the GAME itself (ca or en) — shown as a chip and used as JSON-LD inLanguage
GAMES = [
    dict(
        slug="calcuherois", entry="CalcuHerois.html", shot="calcuherois", emoji="🧮",
        name="CalcuHerois", game_lang="ca", related=["fraccions", "geometria", "vistes"],
        teaches={"ca": "càlcul mental, matemàtiques", "es": "cálculo mental, matemáticas", "en": "mental arithmetic, mathematics"},
        level={"ca": "Primària 3r-6è", "es": "Primaria 3.º-6.º", "en": "Primary, ages 8-12"},
        c=dict(
            ca=dict(
                seo_title="CalcuHerois — Joc de càlcul mental gratuït per a Primària",
                meta="Joc gratuït de càlcul mental per a Primària: 17 missions, herois i rangs per practicar sumes, restes, multiplicacions i divisions. Sense registre ni anuncis.",
                subject="Càlcul mental", grade="Primària 3r-6è",
                lead="Un joc on cada operació ben resolta et fa una mica més heroi.",
                paragraphs=[
                    "CalcuHerois converteix la pràctica del càlcul mental en una aventura: l'alumne supera missions progressives de sumes, restes, multiplicacions, divisions i altres reptes numèrics, i a mesura que encerta va pujant de rang i desbloquejant herois.",
                    "La dificultat creix missió a missió — 17 en total — de manera que cada alumne pot avançar al seu ritme: els primers nivells reforcen el càlcul bàsic i els últims ja demanen agilitat mental de debò. L'autocorrecció és immediata, sense esperes ni castics: si t'equivoques, tornes a provar.",
                    "Per al docent hi ha un espai del professor protegit amb PIN des d'on es pot seguir el progrés del grup. El joc funciona directament al navegador — ordinador, tauleta, mòbil o pissarra digital — i el progrés es desa al dispositiu de l'alumne.",
                ],
                features=[
                    "17 missions progressives de càlcul mental",
                    "Sumes, restes, multiplicacions, divisions i més",
                    "Sistema de rangs i herois per mantenir la motivació",
                    "Espai del professor amb seguiment del grup",
                    "Funciona a navegador, tauleta i pissarra digital",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="CalcuHerois — Juego de cálculo mental gratuito para Primaria",
                meta="Juego gratuito de cálculo mental para Primaria: 17 misiones, héroes y rangos para practicar sumas, restas, multiplicaciones y divisiones. Sin registro ni anuncios.",
                subject="Cálculo mental", grade="Primaria 3.º-6.º",
                lead="Un juego donde cada operación bien resuelta te hace un poco más héroe.",
                paragraphs=[
                    "CalcuHerois convierte la práctica del cálculo mental en una aventura: el alumno supera misiones progresivas de sumas, restas, multiplicaciones, divisiones y otros retos numéricos, y a medida que acierta va subiendo de rango y desbloqueando héroes.",
                    "La dificultad crece misión a misión — 17 en total — de manera que cada alumno puede avanzar a su ritmo: los primeros niveles refuerzan el cálculo básico y los últimos ya exigen verdadera agilidad mental. La autocorrección es inmediata: si te equivocas, vuelves a intentarlo.",
                    "Para el docente hay un espacio del profesor protegido con PIN desde donde se puede seguir el progreso del grupo. El juego funciona directamente en el navegador — ordenador, tableta, móvil o pizarra digital — y el progreso se guarda en el dispositivo del alumno. La interfaz del juego está en catalán.",
                ],
                features=[
                    "17 misiones progresivas de cálculo mental",
                    "Sumas, restas, multiplicaciones, divisiones y más",
                    "Sistema de rangos y héroes para mantener la motivación",
                    "Espacio del profesor con seguimiento del grupo",
                    "Funciona en navegador, tableta y pizarra digital",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="CalcuHerois — Free mental arithmetic game for primary school",
                meta="Free mental arithmetic game for primary school: 17 missions, heroes and ranks to practise addition, subtraction, multiplication and division. No sign-up, no ads.",
                subject="Mental arithmetic", grade="Primary, ages 8-12",
                lead="A game where every operation you get right makes you a little more of a hero.",
                paragraphs=[
                    "CalcuHerois turns mental arithmetic practice into an adventure: students work through progressive missions of addition, subtraction, multiplication, division and other number challenges, climbing ranks and unlocking heroes as they go.",
                    "Difficulty grows mission by mission — 17 in total — so every student can advance at their own pace: the first levels reinforce basic arithmetic and the last ones demand real mental agility. Correction is instant: get it wrong, try again.",
                    "Teachers get a PIN-protected teacher area to follow the group's progress. The game runs right in the browser — computer, tablet, phone or interactive whiteboard — and progress is stored on the student's device. The game interface is in Catalan.",
                ],
                features=[
                    "17 progressive mental arithmetic missions",
                    "Addition, subtraction, multiplication, division and more",
                    "Ranks and heroes to keep motivation up",
                    "Teacher area with group progress",
                    "Works in browser, tablet and interactive whiteboard",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
    dict(
        slug="fraccions", entry="fraccions.html", shot="fraccions", emoji="🍕",
        name="Fraccions", game_lang="ca", related=["calcuherois", "geometria", "ortografia"],
        teaches={"ca": "fraccions, matemàtiques", "es": "fracciones, matemáticas", "en": "fractions, mathematics"},
        level={"ca": "Primària 4t-6è i 1r ESO", "es": "Primaria 4.º-6.º y 1.º ESO", "en": "Ages 9-13"},
        c=dict(
            ca=dict(
                seo_title="Joc de Fraccions online gratuït per a Primària i ESO",
                meta="Joc online gratuït per aprendre fraccions: representació gràfica, equivalències, comparació i operacions, amb mode barreja per repassar-ho tot. Primària i 1r ESO.",
                subject="Fraccions", grade="Primària 4t-6è · 1r ESO",
                lead="Del tros de pizza a les operacions: les fraccions, jugant.",
                paragraphs=[
                    "Les fraccions són un dels esculls clàssics de les matemàtiques a Primària i primer d'ESO. Aquest joc les treballa des de diverses portes d'entrada: la representació gràfica, les fraccions equivalents, la comparació i les operacions, cadascuna amb el seu propi mode de joc.",
                    "El mode barreja combina preguntes de tots els temes, ideal per repassar abans d'un control o com a repte final. Cada resposta té correcció immediata, i el sistema d'avatars i progressió fa que l'alumnat tingui ganes de tornar-hi.",
                    "Com tots els jocs d'aquesta col·lecció, funciona directament al navegador sense instal·lar res ni registrar-se, i el progrés de cada alumne queda desat al seu dispositiu.",
                ],
                features=[
                    "Diversos modes per entendre el concepte de fracció",
                    "Representació gràfica, equivalències i comparació",
                    "Pràctica d'operacions amb fraccions",
                    "Mode barreja per repassar-ho tot",
                    "Avatars i progressió per a cada alumne",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="Juego de Fracciones online gratuito para Primaria y ESO",
                meta="Juego online gratuito para aprender fracciones: representación gráfica, equivalencias, comparación y operaciones, con modo mezcla para repasarlo todo. Primaria y 1.º ESO.",
                subject="Fracciones", grade="Primaria 4.º-6.º · 1.º ESO",
                lead="Del trozo de pizza a las operaciones: las fracciones, jugando.",
                paragraphs=[
                    "Las fracciones son uno de los escollos clásicos de las matemáticas en Primaria y primero de ESO. Este juego las trabaja desde varias puertas de entrada: la representación gráfica, las fracciones equivalentes, la comparación y las operaciones, cada una con su propio modo de juego.",
                    "El modo mezcla combina preguntas de todos los temas, ideal para repasar antes de un examen o como reto final. Cada respuesta tiene corrección inmediata, y el sistema de avatares y progresión hace que el alumnado tenga ganas de volver.",
                    "Como todos los juegos de esta colección, funciona directamente en el navegador sin instalar nada ni registrarse, y el progreso de cada alumno queda guardado en su dispositivo. La interfaz del juego está en catalán.",
                ],
                features=[
                    "Varios modos para entender el concepto de fracción",
                    "Representación gráfica, equivalencias y comparación",
                    "Práctica de operaciones con fracciones",
                    "Modo mezcla para repasarlo todo",
                    "Avatares y progresión para cada alumno",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="Free online Fractions game for primary school",
                meta="Free online game to learn fractions: visual representation, equivalent fractions, comparison and operations, plus a mix mode to revise everything. Ages 9-13.",
                subject="Fractions", grade="Ages 9-13",
                lead="From pizza slices to operations: fractions, through play.",
                paragraphs=[
                    "Fractions are one of the classic stumbling blocks of primary school maths. This game approaches them from several angles: visual representation, equivalent fractions, comparison and operations, each with its own game mode.",
                    "The mix mode combines questions from every topic — perfect for revising before a test or as a final challenge. Every answer is corrected instantly, and the avatar and progression system keeps students coming back.",
                    "Like every game in this collection, it runs right in the browser with nothing to install and no sign-up, and each student's progress is stored on their device. The game interface is in Catalan.",
                ],
                features=[
                    "Several modes to understand what a fraction is",
                    "Visual representation, equivalences and comparison",
                    "Practice of operations with fractions",
                    "Mix mode to revise everything",
                    "Avatars and progression for every student",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
    dict(
        slug="geometria", entry="index.html", shot="geometria", emoji="🔺",
        name="Geometria", game_lang="ca", related=["vistes", "fraccions", "calcuherois"],
        teaches={"ca": "geometria, figures planes", "es": "geometría, figuras planas", "en": "geometry, plane shapes"},
        level={"ca": "Primària 5è - 2n ESO", "es": "Primaria 5.º - 2.º ESO", "en": "Ages 10-14"},
        c=dict(
            ca=dict(
                seo_title="Joc de Geometria online gratuït (Primària i ESO)",
                meta="Joc online gratuït de geometria: figures planes i les seves propietats amb autocorrecció immediata. Per a Primària (5è-6è) i primer cicle d'ESO.",
                subject="Geometria", grade="Primària 5è - ESO 2n",
                lead="Figures, costats, angles i propietats — apresos jugant, no memoritzant.",
                paragraphs=[
                    "Aquest joc treballa el <strong>perímetre i l'àrea</strong> d'onze figures planes: quadrat, rectangle, triangle, romboide, rombe, trapezi, pentàgon, hexàgon, octàgon i cercle, més un bloc per identificar-les. Cada figura es dibuixa a escala i amb les cotes fora del dibuix, de manera que les mides sempre es llegeixen bé.",
                    "Hi ha <strong>quatre maneres de treballar cada figura</strong>: practicar el perímetre i l'àrea, fer-ho <strong>al revés</strong> (donada l'àrea, trobar la mesura que falta), resoldre <strong>problemes amb context</strong>, i el <strong>repte</strong> de cinc seguides sense fallar. Amb tres nivells de dificultat, i un botó «Com es fa?» amb la teoria i un exemple resolt abans de respondre.",
                    "Tot és autocorrectiu: l'alumne rep la resposta a l'instant i pot repetir tantes vegades com calgui. El sistema d'avatars personalitzables fa que cadascú tingui el seu personatge i el seu progrés.",
                    "Funciona al navegador de qualsevol dispositiu — també a la pissarra digital de l'aula — sense instal·lació ni registre.",
                ],
                features=[
                    "Perímetre i àrea d'11 figures planes, amb el dibuix a escala",
                    "4 maneres de treballar-les: practicar, al revés, problemes i repte",
                    "Tres nivells de dificultat i repàs intel·ligent",
                    "Teoria amb exemple resolt a cada exercici",
                    "Repte mestre i repte del dia, igual per a tota la classe",
                    "Autocorrecció immediata",
                    "Avatars personalitzables",
                    "Dificultat adequada de 5è de Primària a 2n d'ESO",
                    "Funciona a navegador, tauleta i pissarra digital",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="Juego de Geometría online gratuito (Primaria y ESO)",
                meta="Juego online gratuito de geometría: perímetro y área de 11 figuras planas, problemas con contexto y retos, con autocorrección inmediata. Para Primaria (5.º-6.º) y primer ciclo de ESO.",
                subject="Geometría", grade="Primaria 5.º - ESO 2.º",
                lead="Figuras, lados, ángulos y propiedades — aprendidos jugando, no memorizando.",
                paragraphs=[
                    "Este juego trabaja el <strong>perímetro y el área</strong> de once figuras planas: cuadrado, rectángulo, triángulo, romboide, rombo, trapecio, pentágono, hexágono, octógono y círculo, más un bloque para identificarlas. Cada figura se dibuja a escala y con las cotas fuera del dibujo, de manera que las medidas siempre se leen bien.",
                    "Hay <strong>cuatro maneras de trabajar cada figura</strong>: practicar el perímetro y el área, hacerlo <strong>al revés</strong> (dada el área, encontrar la medida que falta), resolver <strong>problemas con contexto</strong>, y el <strong>reto</strong> de cinco seguidas sin fallar. Con tres niveles de dificultad, y un botón «¿Cómo se hace?» con la teoría y un ejemplo resuelto antes de responder.",
                    "Todo es autocorrectivo: el alumno recibe la respuesta al instante y puede repetir tantas veces como haga falta. El sistema de avatares personalizables hace que cada uno tenga su personaje y su progreso.",
                    "Funciona en el navegador de cualquier dispositivo — también en la pizarra digital del aula — sin instalación ni registro. La interfaz del juego está en catalán.",
                ],
                features=[
                    "Perímetro y área de 11 figuras planas, con el dibujo a escala",
                    "4 maneras de trabajarlas: practicar, al revés, problemas y reto",
                    "Tres niveles de dificultad y repaso inteligente",
                    "Teoría con ejemplo resuelto en cada ejercicio",
                    "Reto maestro y reto del día, igual para toda la clase",
                    "Autocorrección inmediata",
                    "Avatares personalizables",
                    "Dificultad adecuada de 5.º de Primaria a 2.º de ESO",
                    "Funciona en navegador, tableta y pizarra digital",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="Free online Geometry game (primary and lower secondary)",
                meta="Free online geometry game: perimeter and area of 11 plane shapes, word problems and challenges, with instant correction. For ages 10 to 14.",
                subject="Geometry", grade="Ages 10-14",
                lead="Shapes, sides, angles and properties — learned by playing, not memorising.",
                paragraphs=[
                    "This game works on the <strong>perimeter and area</strong> of eleven plane shapes: square, rectangle, triangle, rhomboid, rhombus, trapezium, pentagon, hexagon, octagon and circle, plus a block for identifying them. Every shape is drawn to scale with the dimensions outside the drawing, so the measurements always read clearly.",
                    "There are <strong>four ways to work on each shape</strong>: practise perimeter and area, do it <strong>backwards</strong> (given the area, find the missing measurement), solve <strong>word problems</strong>, and the <strong>challenge</strong> of five in a row without a mistake. With three difficulty levels, and a \"How do I do it?\" button with the theory and a worked example before answering.",
                    "Everything is self-correcting: students get the answer instantly and can repeat as many times as needed. The customisable avatar system gives everyone their own character and their own progress.",
                    "It works in the browser of any device — including the classroom's interactive whiteboard — with no installation and no sign-up. The game interface is in Catalan.",
                ],
                features=[
                    "Perimeter and area of 11 plane shapes, drawn to scale",
                    "4 ways to work on them: practice, backwards, word problems and challenge",
                    "Three difficulty levels and smart revision",
                    "Theory with a worked example in every exercise",
                    "Master challenge and daily challenge, the same for the whole class",
                    "Instant self-correction",
                    "Customisable avatars",
                    "Difficulty suited to ages 10-14",
                    "Works in browser, tablet and interactive whiteboard",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
    dict(
        slug="quina-hora-es", entry="index.html", shot="quina-hora-es", emoji="🕐",
        name="Quina hora és?", game_lang="ca", related=["what-time-is-it", "lletra-a-lletra", "aula-acollida"],
        teaches={"ca": "lectura de l'hora, sistema de quarts català", "es": "lectura de la hora, sistema catalán de cuartos", "en": "telling the time in Catalan, the quarters system"},
        level={"ca": "Primària 1r-3r", "es": "Primaria 1.º-3.º", "en": "Ages 6-9"},
        c=dict(
            ca=dict(
                seo_title="Quina hora és? — Joc per aprendre les hores en català",
                meta="Joc gratuït per aprendre a llegir l'hora en català amb el sistema de quarts: rellotge analògic interactiu, 2 modes i 5 estils de rellotge. Primària 1r-3r.",
                subject="Mesura del temps", grade="Primària 1r-3r",
                lead="Un quart de dues, dos quarts de tres… el sistema català de quarts, dominat jugant.",
                paragraphs=[
                    "Llegir l'hora en català té la seva pròpia gramàtica: el sistema de quarts (\"un quart de dues\", \"dos quarts i mig de cinc\") no s'assembla a com es diu en castellà ni en anglès, i costa de consolidar. Aquest joc el treballa específicament, amb un rellotge analògic interactiu.",
                    "Hi ha dos modes de joc — per aprendre'n i per posar-se a prova — i cinc estils de rellotge diferents perquè l'alumnat s'acostumi a llegir l'hora en qualsevol esfera. La pantalla del professor permet fer dictats d'hores a tota la classe.",
                    "Ideal per a cicle inicial i mitjà de Primària, i també per a l'aula d'acollida, on el sistema de quarts és una de les particularitats del català que més sorprèn.",
                ],
                features=[
                    "El sistema tradicional català de quarts",
                    "Rellotge analògic interactiu i manipulable",
                    "2 modes: aprendre i practicar",
                    "5 estils de rellotge diferents",
                    "Pantalla del professor per a dictats d'hores",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="Quina hora és? — Juego para aprender las horas en catalán",
                meta="Juego gratuito para aprender a leer la hora en catalán con el sistema de cuartos: reloj analógico interactivo, 2 modos y 5 estilos de reloj. Primaria 1.º-3.º.",
                subject="Medida del tiempo", grade="Primaria 1.º-3.º",
                lead="Un quart de dues, dos quarts de tres… el sistema catalán de cuartos, dominado jugando.",
                paragraphs=[
                    "Leer la hora en catalán tiene su propia gramática: el sistema de cuartos (\"un quart de dues\", \"dos quarts i mig de cinc\") no se parece a cómo se dice en castellano ni en inglés, y cuesta de consolidar. Este juego lo trabaja específicamente, con un reloj analógico interactivo.",
                    "Hay dos modos de juego — para aprender y para ponerse a prueba — y cinco estilos de reloj distintos para que el alumnado se acostumbre a leer la hora en cualquier esfera. La pantalla del profesor permite hacer dictados de horas a toda la clase.",
                    "Ideal para ciclo inicial y medio de Primaria, y también para el aula de acogida, donde el sistema de cuartos es una de las particularidades del catalán que más sorprende. El juego está en catalán — es precisamente su propósito.",
                ],
                features=[
                    "El sistema tradicional catalán de cuartos",
                    "Reloj analógico interactivo y manipulable",
                    "2 modos: aprender y practicar",
                    "5 estilos de reloj diferentes",
                    "Pantalla del profesor para dictados de horas",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="Quina hora és? — Game to learn telling the time in Catalan",
                meta="Free game to learn telling the time in Catalan with the traditional quarters system: interactive analogue clock, 2 modes and 5 clock styles. Ages 6-9.",
                subject="Telling the time", grade="Ages 6-9",
                lead="Un quart de dues, dos quarts de tres… the Catalan quarters system, mastered through play.",
                paragraphs=[
                    "Telling the time in Catalan has a grammar of its own: the quarters system (\"un quart de dues\", \"dos quarts i mig de cinc\") is unlike Spanish or English, and takes real practice to stick. This game targets it specifically, with an interactive analogue clock.",
                    "There are two game modes — one to learn, one to test yourself — and five different clock styles so learners get used to reading any clock face. The teacher screen lets you dictate times to the whole class.",
                    "Ideal for the first years of primary school, and also for newcomer classes, where the quarters system is one of the most surprising quirks of Catalan. The game is in Catalan — that is precisely its point.",
                ],
                features=[
                    "The traditional Catalan quarters system",
                    "Interactive, draggable analogue clock",
                    "2 modes: learn and practise",
                    "5 different clock styles",
                    "Teacher screen for time dictations",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
    dict(
        slug="lletra-a-lletra", entry="index.html", shot="lletra-a-lletra", emoji="📖",
        name="Lletra a Lletra", game_lang="ca", related=["aula-acollida", "ortografia", "quina-hora-es"],
        teaches={"ca": "lectoescriptura en català", "es": "lectoescritura en catalán", "en": "literacy in Catalan"},
        level={"ca": "Infantil P5 - Primària 2n, i persones adultes", "es": "Infantil P5 - Primaria 2.º, y personas adultas", "en": "Ages 5-8, and adult learners"},
        c=dict(
            ca=dict(
                seo_title="Lletra a Lletra — Joc de lectoescriptura en català gratuït",
                meta="Joc gratuït de lectoescriptura en català: escoltar, completar, separar síl·labes, associar i llegir paraules, amb veu sintetitzada. Per a infants, adults i aula d'acollida.",
                subject="Lectoescriptura", grade="Infantil P5 - Primària 2n · Adults",
                lead="Aprendre a llegir i escriure en català, paraula a paraula i amb veu pròpia.",
                paragraphs=[
                    "Lletra a Lletra és un joc de lectoescriptura en català amb sis maneres de treballar cada paraula: escoltar-la, completar-ne les lletres que falten, separar-la en síl·labes, associar-la amb la seva imatge i llegir-la. Cada activitat sona: el joc llegeix en veu alta amb síntesi de veu en català.",
                    "Està pensat per a dos públics que sovint queden desatesos alhora: els infants que comencen (P5 fins a 2n de Primària) i les persones adultes que aprenen a llegir i escriure en català, per exemple a l'aula d'acollida o a l'escola d'adults. Els sis perfils permeten que diverses persones comparteixin el mateix dispositiu sense barrejar progressos.",
                    "Com sempre, funciona directament al navegador, sense registre, i és completament gratuït.",
                ],
                features=[
                    "6 modes: escoltar, completar, síl·labes, associar, llegir…",
                    "Veu sintetitzada en català a totes les activitats",
                    "6 perfils per compartir dispositiu",
                    "Pensat per a infants i per a persones adultes",
                    "Ideal per a aula d'acollida i escola d'adults",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="Lletra a Lletra — Juego de lectoescritura en catalán gratuito",
                meta="Juego gratuito de lectoescritura en catalán: escuchar, completar, separar sílabas, asociar y leer palabras, con voz sintetizada. Para niños, adultos y aula de acogida.",
                subject="Lectoescritura", grade="Infantil P5 - Primaria 2.º · Adultos",
                lead="Aprender a leer y escribir en catalán, palabra a palabra y con voz propia.",
                paragraphs=[
                    "Lletra a Lletra es un juego de lectoescritura en catalán con seis maneras de trabajar cada palabra: escucharla, completar las letras que faltan, separarla en sílabas, asociarla con su imagen y leerla. Cada actividad suena: el juego lee en voz alta con síntesis de voz en catalán.",
                    "Está pensado para dos públicos que a menudo quedan desatendidos a la vez: los niños que empiezan (P5 hasta 2.º de Primaria) y las personas adultas que aprenden a leer y escribir en catalán, por ejemplo en el aula de acogida o la escuela de adultos. Los seis perfiles permiten que varias personas compartan el mismo dispositivo sin mezclar progresos.",
                    "Como siempre, funciona directamente en el navegador, sin registro, y es completamente gratuito.",
                ],
                features=[
                    "6 modos: escuchar, completar, sílabas, asociar, leer…",
                    "Voz sintetizada en catalán en todas las actividades",
                    "6 perfiles para compartir dispositivo",
                    "Pensado para niños y para personas adultas",
                    "Ideal para aula de acogida y escuela de adultos",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="Lletra a Lletra — Free Catalan literacy game",
                meta="Free Catalan literacy game: listen, complete, split into syllables, match and read words, with synthesised speech. For children, adults and newcomer classes.",
                subject="Literacy", grade="Ages 5-8 · Adults",
                lead="Learning to read and write in Catalan, word by word and out loud.",
                paragraphs=[
                    "Lletra a Lletra is a Catalan literacy game with six ways to work on each word: listen to it, fill in the missing letters, split it into syllables, match it with its picture and read it. Every activity has sound: the game reads aloud with Catalan speech synthesis.",
                    "It is designed for two audiences that are often overlooked at the same time: children who are just starting (ages 5 to 8) and adults learning to read and write in Catalan, for instance in newcomer classes or adult schools. Six profiles let several people share the same device without mixing up progress.",
                    "As always, it runs right in the browser, with no sign-up, and it is completely free.",
                ],
                features=[
                    "6 modes: listen, complete, syllables, match, read…",
                    "Catalan synthesised speech in every activity",
                    "6 profiles to share a device",
                    "Designed for children and for adult learners",
                    "Ideal for newcomer classes and adult schools",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
    dict(
        slug="ortografia", entry="index.html", shot="ortografia", emoji="✍️",
        name="Ortografia", game_lang="ca", related=["lletra-a-lletra", "aula-acollida", "fraccions"],
        teaches={"ca": "ortografia catalana", "es": "ortografía catalana", "en": "Catalan spelling"},
        level={"ca": "Primària 5è - ESO 2n", "es": "Primaria 5.º - ESO 2.º", "en": "Ages 10-14"},
        c=dict(
            ca=dict(
                seo_title="Joc d'Ortografia Catalana online gratuït",
                meta="Joc online gratuït d'ortografia catalana: accentuació, accent diacrític, apòstrof, dièresi, g/j, x/ix/tx/ig, plurals, majúscules, barbarismes i puntuació — 18 blocs temàtics autocorrectius.",
                subject="Ortografia", grade="Primària 5è - ESO 2n",
                lead="L'ortografia catalana, bloc a bloc i sense por del bolígraf vermell.",
                paragraphs=[
                    "<strong>Divuit blocs temàtics</strong> cobreixen els punts on l'ortografia catalana fa més mal: l'accentuació i l'accent diacrític, l'apòstrof, la dièresi, la g i la j, la x/ix/tx/ig, la tg/tj/tz, la r i la rr, la essa sorda i la sonora, la ce trencada, l'ela geminada, la h muda, la m davant de b i p, els plurals, les majúscules, els barbarismes, la coma i la resta de signes de puntuació. Cada bloc es pot treballar per separat, de manera que el joc s'adapta al tema que s'estigui fent a classe.",
                    "Cada bloc té <strong>cinc maneres de jugar-hi</strong>: omplir el buit, triar la paraula ben escrita, classificar, buscar l'error dins d'una frase i <strong>dictat</strong> (el joc llegeix la paraula en veu alta i l'alumne l'escriu). I tres nivells de dificultat.",
                    "Totes les activitats són autocorrectives i es poden repetir tantes vegades com calgui: l'error no penalitza, ensenya. La progressió queda desada al dispositiu de cada alumne.",
                    "És una eina de repàs perfecta per als últims cursos de Primària, i també funciona molt bé com a reforç a l'ESO i a l'aula d'acollida.",
                ],
                features=[
                    "18 blocs temàtics i més de 500 paraules i frases",
                    "Accentuació, accent diacrític, apòstrof, dièresi, g/j, plurals, majúscules, barbarismes…",
                    "5 maneres de jugar-hi a cada bloc, dictat inclòs",
                    "Tres nivells de dificultat i repàs intel·ligent",
                    "Cada regla explicada amb exemples abans i després de respondre",
                    "Panell del professor: quines regles falla més la classe",
                    "Activitats autocorrectives i repetibles",
                    "Útil de final de Primària fins a l'ESO i l'aula d'acollida",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="Juego de Ortografía Catalana online gratuito",
                meta="Juego online gratuito de ortografía catalana: acentuación, acento diacrítico, apóstrofo, diéresis, g/j, x/ix/tx/ig, plurales, mayúsculas, barbarismos y puntuación — 18 bloques temáticos autocorrectivos.",
                subject="Ortografía", grade="Primaria 5.º - ESO 2.º",
                lead="La ortografía catalana, bloque a bloque y sin miedo al bolígrafo rojo.",
                paragraphs=[
                    "<strong>Dieciocho bloques temáticos</strong> cubren los puntos donde la ortografía catalana duele más: la acentuación y el acento diacrítico, el apóstrofo, la diéresis, la g y la j, la x/ix/tx/ig, la tg/tj/tz, la r y la rr, la ese sorda y la sonora, la ce trencada, la ele geminada, la h muda, la m delante de b y p, los plurales, las mayúsculas, los barbarismos, la coma y el resto de signos de puntuación. Cada bloque se puede trabajar por separado, de manera que el juego se adapta al tema que se esté haciendo en clase.",
                    "Cada bloque tiene <strong>cinco maneras de jugar</strong>: rellenar el hueco, elegir la palabra bien escrita, clasificar, buscar el error dentro de una frase y <strong>dictado</strong> (el juego lee la palabra en voz alta y el alumno la escribe). Y tres niveles de dificultad.",
                    "Todas las actividades son autocorrectivas y se pueden repetir tantas veces como haga falta: el error no penaliza, enseña. La progresión queda guardada en el dispositivo de cada alumno.",
                    "Es una herramienta de repaso perfecta para los últimos cursos de Primaria, y también funciona muy bien como refuerzo en la ESO y en el aula de acogida. El juego está en catalán, naturalmente.",
                ],
                features=[
                    "18 bloques temáticos y más de 500 palabras y frases",
                    "Acentuación, acento diacrítico, apóstrofo, diéresis, g/j, plurales, mayúsculas, barbarismos…",
                    "5 maneras de jugar en cada bloque, dictado incluido",
                    "Tres niveles de dificultad y repaso inteligente",
                    "Cada regla explicada con ejemplos antes y después de responder",
                    "Panel del profesor: qué reglas falla más la clase",
                    "Actividades autocorrectivas y repetibles",
                    "Útil desde final de Primaria hasta la ESO y el aula de acogida",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="Free online Catalan Spelling game",
                meta="Free online Catalan spelling game: accents, diacritics, apostrophes, diaeresis, g/j, plurals, capitals, loanwords and punctuation — 18 self-correcting topic blocks.",
                subject="Spelling", grade="Ages 10-14",
                lead="Catalan spelling, block by block and with no fear of the red pen.",
                paragraphs=[
                    "<strong>Eighteen topic blocks</strong> cover the points where Catalan spelling hurts most: accents and the diacritic accent, the apostrophe, the diaeresis, g and j, x/ix/tx/ig, tg/tj/tz, r and rr, voiced and voiceless s, ç, the geminate l, the silent h, m before b and p, plurals, capital letters, loanwords, the comma and the rest of the punctuation marks. Each block can be practised separately, so the game adapts to whatever is being covered in class.",
                    "Every block has <strong>five ways to play</strong>: fill the gap, pick the correctly spelt word, sort words into groups, find the mistake inside a sentence, and <strong>dictation</strong> (the game reads the word aloud and the student types it). Plus three difficulty levels.",
                    "Every activity is self-correcting and can be repeated as many times as needed: mistakes don't punish, they teach. Progression is stored on each student's device.",
                    "It is a perfect revision tool for the last years of primary school, and also works well as reinforcement in secondary and in newcomer classes. The game is in Catalan, naturally.",
                ],
                features=[
                    "18 topic blocks and over 500 words and sentences",
                    "Accents, diacritics, apostrophe, diaeresis, g/j, plurals, capitals, loanwords…",
                    "5 ways to play in every block, dictation included",
                    "Three difficulty levels and smart revision",
                    "Every rule explained with examples before and after answering",
                    "Teacher panel: which rules the class gets wrong most",
                    "Self-correcting, repeatable activities",
                    "Useful from late primary through secondary and newcomer classes",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
    dict(
        slug="aula-acollida", entry="index.html", shot="aula-acollida", emoji="🌍",
        name="Jocs Aula d'Acollida", game_lang="ca", related=["lletra-a-lletra", "ortografia", "quina-hora-es"],
        teaches={"ca": "vocabulari català, català per a nouvinguts", "es": "vocabulario catalán, catalán para recién llegados", "en": "Catalan vocabulary, Catalan for newcomers"},
        level={"ca": "Tots els nivells — aula d'acollida", "es": "Todos los niveles — aula de acogida", "en": "All levels — newcomer classes"},
        c=dict(
            ca=dict(
                seo_title="Jocs Aula d'Acollida — Català per a alumnat nouvingut",
                meta="Jocs gratuïts de vocabulari català per a alumnat nouvingut: 12 unitats temàtiques, 16 modes de joc, més de 400 paraules amb imatge i àudio, i repàs intel·ligent.",
                subject="Acollida · Llengua", grade="Tots els nivells",
                lead="Les primeres 400 paraules en català, apreses jugant des del primer dia.",
                paragraphs=[
                    "Quan un alumne acaba d'arribar i ho ha d'aprendre tot, el vocabulari bàsic és la primera porta. Aquest conjunt de jocs el treballa amb 12 unitats temàtiques — el cos, la casa, el menjar, l'escola… — i més de 400 paraules, cadascuna amb la seva imatge i el seu àudio.",
                    "Els 16 modes de joc ataquen cada paraula des d'angles diferents: reconèixer-la, escriure-la, escoltar-la, relacionar-la. El repàs intel·ligent recupera automàticament les paraules que més costen a cada alumne, i el mode de lectura fàcil acompanya qui encara llegeix amb dificultat.",
                    "El sistema d'experiència i progressió fa visible l'avenç — cosa que, per a un alumne nouvingut, val or. Tot funciona al navegador, gratuïtament i sense registre.",
                ],
                features=[
                    "12 unitats temàtiques de vocabulari essencial",
                    "Més de 400 paraules amb imatge i àudio",
                    "16 modes de joc diferents",
                    "Repàs intel·ligent de les paraules que costen més",
                    "Mode de lectura fàcil",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="Jocs Aula d'Acollida — Catalán para alumnado recién llegado",
                meta="Juegos gratuitos de vocabulario catalán para alumnado recién llegado: 12 unidades temáticas, 16 modos de juego, más de 400 palabras con imagen y audio, y repaso inteligente.",
                subject="Acogida · Lengua", grade="Todos los niveles",
                lead="Las primeras 400 palabras en catalán, aprendidas jugando desde el primer día.",
                paragraphs=[
                    "Cuando un alumno acaba de llegar y tiene que aprenderlo todo, el vocabulario básico es la primera puerta. Este conjunto de juegos lo trabaja con 12 unidades temáticas — el cuerpo, la casa, la comida, la escuela… — y más de 400 palabras, cada una con su imagen y su audio.",
                    "Los 16 modos de juego atacan cada palabra desde ángulos distintos: reconocerla, escribirla, escucharla, relacionarla. El repaso inteligente recupera automáticamente las palabras que más cuestan a cada alumno, y el modo de lectura fácil acompaña a quien todavía lee con dificultad.",
                    "El sistema de experiencia y progresión hace visible el avance — algo que, para un alumno recién llegado, vale oro. Todo funciona en el navegador, gratis y sin registro.",
                ],
                features=[
                    "12 unidades temáticas de vocabulario esencial",
                    "Más de 400 palabras con imagen y audio",
                    "16 modos de juego diferentes",
                    "Repaso inteligente de las palabras que más cuestan",
                    "Modo de lectura fácil",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="Jocs Aula d'Acollida — Catalan for newcomer students",
                meta="Free Catalan vocabulary games for newcomer students: 12 thematic units, 16 game modes, over 400 words with picture and audio, and smart revision.",
                subject="Newcomers · Language", grade="All levels",
                lead="Your first 400 words in Catalan, learned through play from day one.",
                paragraphs=[
                    "When a student has just arrived and has to learn everything, basic vocabulary is the first door. This set of games works on it through 12 thematic units — the body, the house, food, school… — and over 400 words, each with its picture and its audio.",
                    "The 16 game modes attack each word from different angles: recognise it, write it, listen to it, relate it. Smart revision automatically brings back the words each student struggles with most, and the easy-reading mode supports those who still read with difficulty.",
                    "The experience and progression system makes progress visible — which, for a newcomer student, is worth gold. Everything runs in the browser, free and with no sign-up.",
                ],
                features=[
                    "12 thematic units of essential vocabulary",
                    "Over 400 words with picture and audio",
                    "16 different game modes",
                    "Smart revision of the hardest words",
                    "Easy-reading mode",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
    dict(
        slug="al-mercat", entry="index.html", shot="al-mercat", emoji="🛒", pdf=True,
        name="Al Mercat!", game_lang="ca", related=["aula-acollida", "calcuherois", "fraccions"],
        teaches={"ca": "suma, resta i multiplicació amb euros, decimals simples i preus per quilo", "es": "suma, resta y multiplicación con euros, decimales sencillos y precios por kilo", "en": "addition, subtraction and multiplication with euros, simple decimals and prices per kilo"},
        level={"ca": "1r ESO — aula d'acollida", "es": "1º ESO — aula de acogida", "en": "Age 12-13 — newcomer classes"},
        c=dict(
            ca=dict(
                seo_title="Al Mercat! — Mates amb euros per a 1r d'ESO i aula d'acollida",
                meta="Joc gratuït de matemàtiques amb monedes i bitllets d'euro: sumar, restar i multiplicar comprant al mercat. 10 nivells, de l'1 € als preus per quilo, en català, castellà o només icones i veu.",
                subject="Acollida · Matemàtiques", grade="1r ESO · Aula d'acollida",
                lead="Compra al mercat amb euros: monedes, bitllets, cèntims i preus per quilo.",
                paragraphs=[
                    "Al Mercat! és un joc de matemàtiques per a alumnat de 1r d'ESO amb un nivell baix de matemàtiques o que encara no domina l'idioma. L'alumne compra pa, llet, ous, fruita, botifarra o pernil salat en una parada de mercat i paga posant monedes i bitllets d'euro, dibuixats com els reals, al mostrador: pot arrossegar-los o tocar-los.",
                    "Els deu nivells avancen molt a poc a poc: de «5 pomes a 1 € cada una» a llistes de la compra, preus amb mig euro i cèntims (1,25 €), el canvi — on l'alumne fa de botiguer — i, finalment, els preus per quilo amb mig quilo i quarts de quilo. Així es treballen la <strong>suma, la resta i la multiplicació</strong> d'una manera concreta i molt visual. Cada dia hi ha un repte nou.",
                    "Pensat per a l'aula d'acollida: cada alumne tria l'idioma del joc (català, castellà o només icones amb veu que llegeix l'enunciat), hi ha ajudes visuals i un comptador de suport que el professor pot activar o treure. El panell del professor mostra l'evolució de cada alumne i exporta les dades a CSV.",
                ],
                features=[
                    "10 nivells: de l'1 € als preus per quilo",
                    "Monedes d'1 cèntim a 2 € i bitllets de 5 a 50 €, arrossegables o tocables",
                    "Botiga catalana: pa, llet, ous, fruita, botifarra, pernil salat…",
                    "Català, castellà o només icones + veu (per alumne)",
                    "Perfils, avatars, trofeus i repte del dia",
                    "Panell del professor amb exportació a CSV",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="Al Mercat! — Mates con euros para 1º de ESO y aula de acogida",
                meta="Juego gratuito de matemáticas con monedas y billetes de euro: sumar, restar y multiplicar comprando en el mercado. 10 niveles, del 1 € a los precios por kilo, en catalán, castellano o solo iconos y voz.",
                subject="Acogida · Matemáticas", grade="1º ESO · Aula de acogida",
                lead="Compra en el mercado con euros: monedas, billetes, céntimos y precios por kilo.",
                paragraphs=[
                    "Al Mercat! es un juego de matemáticas para alumnado de 1º de ESO con un nivel bajo de matemáticas o que aún no domina el idioma. El alumno compra pan, leche, huevos, fruta, butifarra o jamón en un puesto de mercado y paga poniendo monedas y billetes de euro, dibujados como los reales, en el mostrador: puede arrastrarlos o tocarlos.",
                    "Los diez niveles avanzan muy poco a poco: de «5 manzanas a 1 € cada una» a listas de la compra, precios con medio euro y céntimos (1,25 €), la vuelta — donde el alumno hace de tendero — y, por último, los precios por kilo con medio kilo y cuartos de kilo. Así se trabajan la <strong>suma, la resta y la multiplicación</strong> de forma concreta y muy visual. Cada día hay un reto nuevo.",
                    "Pensado para el aula de acogida: cada alumno elige el idioma del juego (catalán, castellano o solo iconos con voz que lee el enunciado), hay ayudas visuales y un contador de apoyo que el profesor puede activar o quitar. El panel del profesor muestra la evolución de cada alumno y exporta los datos a CSV.",
                ],
                features=[
                    "10 niveles: del 1 € a los precios por kilo",
                    "Monedas de 1 céntimo a 2 € y billetes de 5 a 50 €, arrastrables o tocables",
                    "Tienda catalana: pan, leche, huevos, fruta, butifarra, jamón…",
                    "Catalán, castellano o solo iconos + voz (por alumno)",
                    "Perfiles, avatares, trofeos y reto del día",
                    "Panel del profesor con exportación a CSV",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="Al Mercat! — Maths with euros for newcomer classes and 1st-year ESO",
                meta="Free maths game with euro coins and notes: add, subtract and multiply while shopping at the market. 10 levels, from €1 to prices per kilo, in Catalan, Spanish or icons and voice only.",
                subject="Newcomers · Maths", grade="Age 12-13 · Newcomer classes",
                lead="Shop at the market with euros: coins, notes, cents and prices per kilo.",
                paragraphs=[
                    "Al Mercat! is a maths game for 12-13 year-olds with a low level of maths or who do not yet master the language. Students buy bread, milk, eggs, fruit, sausage or ham at a market stall and pay by putting euro coins and notes — drawn like the real ones — on the counter: they can drag them or just tap them.",
                    "The ten levels move forward very slowly: from “5 apples at €1 each” to shopping lists, prices with half euros and cents (€1.25), giving change — where the student plays the shopkeeper — and finally prices per kilo with half and quarter kilos. It practises <strong>addition, subtraction and multiplication</strong> in a concrete, very visual way. There is a new challenge every day.",
                    "Designed for newcomer classes: each student picks the game language (Catalan, Spanish, or icons only with a voice reading the task aloud), there are visual aids and a helper counter the teacher can switch on or off. The teacher panel shows each student's progress and exports the data to CSV.",
                ],
                features=[
                    "10 levels: from €1 to prices per kilo",
                    "Coins from 1 cent to €2 and notes from €5 to €50, drag or tap",
                    "Catalan-style shop: bread, milk, eggs, fruit, sausage, cured ham…",
                    "Catalan, Spanish or icons + voice (per student)",
                    "Profiles, avatars, trophies and a daily challenge",
                    "Teacher panel with CSV export",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
    dict(
        slug="vistes", entry="index.html", shot="vistes", emoji="📐",
        name="Vistes: Planta, Alçat i Perfil", game_lang="ca", related=["geometria", "calcuherois", "fraccions"],
        teaches={"ca": "sistema dièdric, vistes, dibuix tècnic", "es": "sistema diédrico, vistas, dibujo técnico", "en": "orthographic projection, technical drawing"},
        level={"ca": "ESO 3r-4t i Batxillerat", "es": "ESO 3.º-4.º y Bachillerato", "en": "Ages 14-18"},
        c=dict(
            ca=dict(
                seo_title="Vistes: planta, alçat i perfil — Joc de dibuix tècnic",
                meta="Joc gratuït de dibuix tècnic per practicar el sistema dièdric: peces 3D interactives per deduir planta, alçat i perfil. Per a ESO i Batxillerat.",
                subject="Dibuix tècnic", grade="ESO 3r-4t · Batxillerat",
                lead="Mirar una peça en 3D i veure-hi les tres vistes: l'ull tècnic s'entrena jugant.",
                paragraphs=[
                    "El sistema dièdric — deduir la planta, l'alçat i el perfil d'una peça — és un dels continguts de Tecnologia i dibuix tècnic que més costa de visualitzar. Aquest joc el converteix en una pràctica directa: peces 3D que es poden girar amb el dit o el ratolí, i quatre modes de joc per posar l'ull a prova.",
                    "El motor 3D és propi i lleuger, així que funciona fluid a qualsevol navegador sense instal·lar res. El sistema de perfils amb experiència i trofeus permet que cada alumne segueixi el seu propi progrés.",
                    "Pensat per a segon cicle d'ESO i Batxillerat, i útil també com a preparació per a les PAU de dibuix tècnic.",
                ],
                features=[
                    "Peces 3D interactives que es poden girar",
                    "4 modes de joc sobre el sistema dièdric",
                    "Planta, alçat i perfil amb autocorrecció",
                    "Perfils amb experiència i trofeus",
                    "Motor 3D propi, lleuger, sense instal·lació",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="Vistas: planta, alzado y perfil — Juego de dibujo técnico",
                meta="Juego gratuito de dibujo técnico para practicar el sistema diédrico: piezas 3D interactivas para deducir planta, alzado y perfil. Para ESO y Bachillerato.",
                subject="Dibujo técnico", grade="ESO 3.º-4.º · Bachillerato",
                lead="Mirar una pieza en 3D y ver sus tres vistas: el ojo técnico se entrena jugando.",
                paragraphs=[
                    "El sistema diédrico — deducir la planta, el alzado y el perfil de una pieza — es uno de los contenidos de Tecnología y dibujo técnico que más cuesta visualizar. Este juego lo convierte en una práctica directa: piezas 3D que se pueden girar con el dedo o el ratón, y cuatro modos de juego para poner el ojo a prueba.",
                    "El motor 3D es propio y ligero, así que funciona fluido en cualquier navegador sin instalar nada. El sistema de perfiles con experiencia y trofeos permite que cada alumno siga su propio progreso.",
                    "Pensado para segundo ciclo de ESO y Bachillerato, y útil también como preparación para el dibujo técnico de Selectividad. La interfaz del juego está en catalán.",
                ],
                features=[
                    "Piezas 3D interactivas que se pueden girar",
                    "4 modos de juego sobre el sistema diédrico",
                    "Planta, alzado y perfil con autocorrección",
                    "Perfiles con experiencia y trofeos",
                    "Motor 3D propio, ligero, sin instalación",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="Views: top, front and side — Technical drawing game",
                meta="Free technical drawing game to practise orthographic projection: interactive 3D pieces to deduce top, front and side views. For secondary school.",
                subject="Technical drawing", grade="Ages 14-18",
                lead="Look at a 3D piece and see its three views: the technical eye is trained by playing.",
                paragraphs=[
                    "Orthographic projection — deducing the top, front and side views of a piece — is one of the hardest technical drawing contents to visualise. This game turns it into direct practice: 3D pieces you can rotate with a finger or the mouse, and four game modes to put your eye to the test.",
                    "The 3D engine is custom-built and lightweight, so it runs smoothly in any browser with nothing to install. The profile system with experience points and trophies lets every student track their own progress.",
                    "Designed for upper secondary, and also useful as preparation for university-entrance technical drawing exams. The game interface is in Catalan.",
                ],
                features=[
                    "Interactive 3D pieces you can rotate",
                    "4 game modes on orthographic projection",
                    "Top, front and side views with self-correction",
                    "Profiles with experience points and trophies",
                    "Custom lightweight 3D engine, no installation",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
    dict(
        slug="eines-del-taller", entry="index.html", shot="eines-del-taller", emoji="🧰",
        name="Eines del taller", game_lang="ca", related=["vistes", "geometria", "calcuherois"],
        teaches={"ca": "eines del taller de Tecnologia, famílies d'eines, vocabulari tècnic", "es": "herramientas del taller de Tecnología, familias de herramientas, vocabulario técnico", "en": "technology workshop tools, tool families, technical vocabulary"},
        level={"ca": "ESO 1r", "es": "ESO 1.º", "en": "Ages 12-13"},
        c=dict(
            ca=dict(
                seo_title="Eines del taller — Joc de Tecnologia online gratuït (1r ESO)",
                meta="Joc gratuït per aprendre les 39 eines del taller de Tecnologia: reconeix la foto, el nom i la família de cada eina. Flashcards i 8 jocs per a 1 a 6 jugadors.",
                subject="Tecnologia", grade="ESO 1r",
                lead="Foto, nom i família: aprèn les eines del taller estudiant i jugant.",
                paragraphs=[
                    "Conèixer les eines del taller —de quina família són, com es diuen i per a què serveixen— és el primer pas per treballar amb seguretat a Tecnologia. Aquest joc cobreix les 39 eines de les 10 famílies habituals: percussió, tall, abrasió, perforació, agafar, cargolar, passives, mesurar, soldar i protecció.",
                    "Hi ha una part per estudiar, amb un catàleg i flashcards que recorden quines eines costen més a cada alumne, i una part per practicar i competir amb vuit jocs: classificar, memory, unir, escala de preguntes, ronda ràpida i més. A cada targeta surt una foto diferent de la mateixa eina perquè l'alumne reconegui l'eina i no una imatge concreta.",
                    "Pensat per a 1r d'ESO i per jugar a la pissarra digital amb d'1 a 6 jugadors, o individualment. Cada grup té perfils amb experiència i trofeus, i el progrés es desa al navegador.",
                ],
                features=[
                    "39 eines i 10 famílies del taller de Tecnologia",
                    "Catàleg i flashcards amb repàs de les eines que costen més",
                    "8 jocs: Classifica, Memory, Uneix, Escala d'eines i més",
                    "Una foto diferent de la mateixa eina a cada targeta",
                    "1 a 6 jugadors a la pissarra, perfils i trofeus",
                    "Gratuït, sense registre, sense anuncis i amb mode sense connexió",
                ],
            ),
            es=dict(
                seo_title="Herramientas del taller — Juego de Tecnología online gratis (1.º ESO)",
                meta="Juego gratuito para aprender las 39 herramientas del taller de Tecnología: reconoce la foto, el nombre y la familia de cada herramienta. Flashcards y 8 juegos para 1 a 6 jugadores.",
                subject="Tecnología", grade="ESO 1.º",
                lead="Foto, nombre y familia: aprende las herramientas del taller estudiando y jugando.",
                paragraphs=[
                    "Conocer las herramientas del taller —de qué familia son, cómo se llaman y para qué sirven— es el primer paso para trabajar con seguridad en Tecnología. Este juego cubre las 39 herramientas de las 10 familias habituales: percusión, corte, abrasión, perforación, sujetar, atornillar, pasivas, medir, soldar y protección.",
                    "Hay una parte para estudiar, con un catálogo y flashcards que recuerdan qué herramientas cuestan más a cada alumno, y una parte para practicar y competir con ocho juegos: clasificar, memory, unir, escalera de preguntas, ronda rápida y más. En cada tarjeta sale una foto distinta de la misma herramienta para que el alumno reconozca la herramienta y no una imagen concreta.",
                    "Pensado para 1.º de ESO y para jugar en la pizarra digital con 1 a 6 jugadores, o individualmente. Cada grupo tiene perfiles con experiencia y trofeos, y el progreso se guarda en el navegador. La interfaz del juego está en catalán.",
                ],
                features=[
                    "39 herramientas y 10 familias del taller de Tecnología",
                    "Catálogo y flashcards con repaso de las que más cuestan",
                    "8 juegos: Clasifica, Memory, Une, Escalera de herramientas y más",
                    "Una foto distinta de la misma herramienta en cada tarjeta",
                    "1 a 6 jugadores en la pizarra, perfiles y trofeos",
                    "Gratuito, sin registro, sin anuncios y con modo sin conexión",
                ],
            ),
            en=dict(
                seo_title="Workshop Tools — Free technology class game (ages 12-13)",
                meta="Free game to learn 39 technology workshop tools: recognise the photo, the name and the family of each tool. Flashcards and 8 games for 1 to 6 players.",
                subject="Technology", grade="Ages 12-13",
                lead="Photo, name and family: learn the workshop tools by studying and playing.",
                paragraphs=[
                    "Knowing the workshop tools — which family they belong to, what they are called and what they are for — is the first step to working safely in Technology class. This game covers 39 tools in 10 usual families: striking, cutting, abrasion, drilling, gripping, screwing, passive tools, measuring, soldering and protection.",
                    "There is a study area, with a catalogue and flashcards that bring back the tools each student finds hardest, and a practice and competition area with eight games: sorting, memory, matching, a question ladder, a speed round and more. Each card shows a different photo of the same tool so students learn to recognise the tool, not one particular picture.",
                    "Designed for the first year of secondary school and for playing on the whiteboard with 1 to 6 players, or individually. Every group has profiles with experience points and trophies, and progress is saved in the browser. The game interface is in Catalan.",
                ],
                features=[
                    "39 tools and 10 families from the technology workshop",
                    "Catalogue and flashcards that repeat the hardest tools",
                    "8 games: Sort, Memory, Match, Tool Ladder and more",
                    "A different photo of the same tool on every card",
                    "1 to 6 players on the whiteboard, profiles and trophies",
                    "Free, no sign-up, no ads, and works offline",
                ],
            ),
        ),
    ),
    dict(
        slug="senyals-seguretat", entry="index.html", shot="senyals-seguretat", emoji="🔍",
        name="Detectiu de Senyals", game_lang="ca", related=["eines-del-taller", "vistes", "geometria"],
        teaches={"ca": "senyals de seguretat: colors, formes, pictogrames i significat", "es": "señales de seguridad: colores, formas, pictogramas y significado", "en": "safety signs: colours, shapes, pictograms and meaning"},
        level={"ca": "ESO 1r", "es": "ESO 1.º", "en": "Ages 12-13"},
        c=dict(
            ca=dict(
                seo_title="Detectiu de Senyals — Joc de senyals de seguretat online gratuït (1r ESO)",
                meta="Joc gratuït per aprendre els senyals de seguretat del taller i l'obra: colors, formes i pictogrames. Catàleg, flashcards i 8 modes de joc, també contrarellotge.",
                subject="Tecnologia", grade="ESO 1r",
                lead="Colors, formes i pictogrames: aprèn a llegir els senyals de seguretat del taller i l'obra.",
                paragraphs=[
                    "Saber què vol dir un senyal de seguretat —de quin color és, quina forma té i què indica el pictograma— és imprescindible per moure's amb seguretat pel taller de Tecnologia i per l'obra. Aquest joc recull 51 senyals de prohibició, advertència, obligació, salvament o socors i equips de lluita contra incendis, amb els pictogrames de la norma ISO 7010.",
                    "Hi ha una part per estudiar, amb un catàleg de fitxes i flashcards que fan tornar els senyals que costen més, i una part per practicar amb vuit modes: colors i significat, forma i característiques, construir un senyal peça a peça, siluetes en blanc i negre, memòria, inspector del taller, perill → protecció (EPI) i un repte contrarellotge que barreja totes les preguntes amb el temps que triï l'alumne.",
                    "Cada pregunta explica per què la resposta és correcta. Pensat per a 1r d'ESO i per jugar individualment al mòbil, a la tauleta o a l'ordinador. Cada alumne té el seu perfil amb rangs, trofeus i estadístiques, i el progrés es desa al navegador.",
                ],
                features=[
                    "51 senyals ISO 7010 de cinc tipus, amb la seva fitxa",
                    "Catàleg i flashcards amb repàs dels senyals que costen més",
                    "8 modes: Colors, Forma, Construeix, Siluetes, Memòria, Inspector i més",
                    "Perill → EPI i Inspector del taller, amb explicacions pas a pas",
                    "Repte contrarellotge: tria el temps i respon tantes preguntes com puguis",
                    "Gratuït, sense registre, sense anuncis i amb mode sense connexió",
                ],
            ),
            es=dict(
                seo_title="Detective de Señales — Juego de señales de seguridad online gratis (1.º ESO)",
                meta="Juego gratuito para aprender las señales de seguridad del taller y la obra: colores, formas y pictogramas. Catálogo, flashcards y 8 modos de juego, también contrarreloj.",
                subject="Tecnología", grade="ESO 1.º",
                lead="Colores, formas y pictogramas: aprende a leer las señales de seguridad del taller y la obra.",
                paragraphs=[
                    "Saber qué significa una señal de seguridad —de qué color es, qué forma tiene y qué indica el pictograma— es imprescindible para moverse con seguridad por el taller de Tecnología y por la obra. Este juego recoge 51 señales de prohibición, advertencia, obligación, salvamento o socorro y equipos de lucha contra incendios, con los pictogramas de la norma ISO 7010.",
                    "Hay una parte para estudiar, con un catálogo de fichas y flashcards que hacen volver las señales que más cuestan, y una parte para practicar con ocho modos: colores y significado, forma y características, construir una señal pieza a pieza, siluetas en blanco y negro, memoria, inspector del taller, peligro → protección (EPI) y un reto contrarreloj que mezcla todas las preguntas con el tiempo que elija el alumno.",
                    "Cada pregunta explica por qué la respuesta es correcta. Pensado para 1.º de ESO y para jugar individualmente en el móvil, la tableta o el ordenador. Cada alumno tiene su perfil con rangos, trofeos y estadísticas, y el progreso se guarda en el navegador. La interfaz del juego está en catalán.",
                ],
                features=[
                    "51 señales ISO 7010 de cinco tipos, con su ficha",
                    "Catálogo y flashcards con repaso de las señales que más cuestan",
                    "8 modos: Colores, Forma, Construye, Siluetas, Memoria, Inspector y más",
                    "Peligro → EPI e Inspector del taller, con explicaciones paso a paso",
                    "Reto contrarreloj: elige el tiempo y responde cuantas preguntas puedas",
                    "Gratuito, sin registro, sin anuncios y con modo sin conexión",
                ],
            ),
            en=dict(
                seo_title="Signal Detective — Free safety signs game for technology class (ages 12-13)",
                meta="Free game to learn workshop and building-site safety signs: colours, shapes and pictograms. Catalogue, flashcards and 8 game modes, including a countdown challenge.",
                subject="Technology", grade="Ages 12-13",
                lead="Colours, shapes and pictograms: learn to read workshop and building-site safety signs.",
                paragraphs=[
                    "Knowing what a safety sign means — its colour, its shape and what the pictogram says — is essential for moving safely around the technology workshop and the building site. This game includes 51 signs: prohibition, warning, mandatory, rescue or first aid and fire-fighting equipment, with the ISO 7010 pictograms.",
                    "There is a study area, with a catalogue of sign cards and flashcards that bring back the signs students find hardest, and a practice area with eight modes: colours and meaning, shape and features, building a sign piece by piece, black-and-white silhouettes, memory, workshop inspector, hazard → protective equipment (PPE) and a countdown challenge that mixes every question for as long as the student chooses.",
                    "Every question explains why the answer is right. Designed for the first year of secondary school and for individual play on a phone, tablet or computer. Each student has a profile with ranks, trophies and statistics, and progress is saved in the browser. The game interface is in Catalan.",
                ],
                features=[
                    "51 ISO 7010 signs of five types, each with its own card",
                    "Catalogue and flashcards that repeat the hardest signs",
                    "8 modes: Colours, Shape, Build, Silhouettes, Memory, Inspector and more",
                    "Hazard → PPE and Workshop Inspector, with step-by-step explanations",
                    "Countdown challenge: pick the time and answer as many questions as you can",
                    "Free, no sign-up, no ads, and works offline",
                ],
            ),
        ),
    ),
    dict(
        slug="energia-en-cadena", entry="EnergiaEnCadena.html", shot="energia-en-cadena", emoji="⚡",
        name="Energia en Cadena", game_lang="ca", related=["senyals-seguretat", "eines-del-taller", "vistes"],
        teaches={"ca": "centrals elèctriques: transformacions d'energia, funcionament, sostenibilitat i impacte ambiental", "es": "centrales eléctricas: transformaciones de energía, funcionamiento, sostenibilidad e impacto ambiental", "en": "power stations: energy transformations, how they work, sustainability and environmental impact"},
        level={"ca": "ESO 2n", "es": "ESO 2.º", "en": "Ages 13-14"},
        c=dict(
            ca=dict(
                seo_title="Energia en Cadena — Joc de les centrals elèctriques i l'energia online gratuït (2n ESO)",
                meta="Joc gratuït de preguntes sobre les sis centrals elèctriques: cadenes de transformació d'energia, funcionament pas a pas, sostenibilitat i impacte ambiental. Per equips a classe, en grup o per estudiar sol a la Zona d'estudi.",
                subject="Tecnologia", grade="ESO 2n",
                lead="Potencial, cinètica, mecànica, elèctrica: segueix l'energia dins de cada central.",
                paragraphs=[
                    "Com es transforma l'energia dins d'una central hidroelèctrica, un parc eòlic, una central fotovoltaica, una termosolar, una tèrmica o una nuclear? Aquest joc recull 110 preguntes sobre les sis centrals: les cadenes de transformació d'energia, el funcionament pas a pas, la funció de cada component, i la sostenibilitat, l'impacte ambiental i les mesures per reduir-lo.",
                    "Hi ha vuit tipus de preguntes: tria la correcta, vertader o fals, quina explicació és correcta, troba la paraula equivocada d'una frase, relaciona, ordena el procés, troba l'intrús i completa la cadena d'energia. Cada resposta va acompanyada d'una explicació breu i, sovint, d'una foto d'una central real.",
                    "Es pot jugar de dues maneres. Projectat a classe, d'1 a 6 equips: el professor o la professora pregunta qui diu cada opció, hi assigna els equips i el joc corregeix sol. O bé d'1 a 6 alumnes amb un sol ordinador, responent per torns, amb rebot, comodí i punts per rapidesa. Pensat per a la unitat de les fonts d'energia de 2n d'ESO.",
                    "A més, la Zona d'estudi permet que cada alumne estudiï sol, sense punts ni rànquings. Hi ha una fitxa de teoria de cada central (cadena d'energia, pas a pas, components, avantatges i inconvenients, impacte ambiental), 130 targetes de pregunta i resposta que tornen a sortir si encara no se saben, una pràctica amb les preguntes del joc que corregeix al moment i repeteix les fallades, i un repte per construir la cadena d'energia de cada central.",
                ],
                features=[
                    "110 preguntes de les sis centrals i un bloc per comparar-les",
                    "8 tipus de pregunta, amb cadenes d'energia i «troba l'error»",
                    "Mode projectat: el professor assigna equips i el joc corregeix sol",
                    "Mode grup: 1-6 jugadors en un ordinador, per torns, amb rebot i comodí",
                    "Zona d'estudi per estudiar sol: teoria, targetes, pràctica i construir la cadena",
                    "Explicació a cada pregunta i fotos de centrals reals",
                    "Gratuït, sense registre i sense anuncis; un sol fitxer que funciona sense connexió",
                ],
            ),
            es=dict(
                seo_title="Energia en Cadena — Juego de las centrales eléctricas y la energía online gratis (2.º ESO)",
                meta="Juego gratuito de preguntas sobre las seis centrales eléctricas: cadenas de transformación de energía, funcionamiento paso a paso, sostenibilidad e impacto ambiental. Por equipos en clase, en grupo o para estudiar solo en la Zona de estudio.",
                subject="Tecnología", grade="ESO 2.º",
                lead="Potencial, cinética, mecánica, eléctrica: sigue la energía dentro de cada central.",
                paragraphs=[
                    "¿Cómo se transforma la energía dentro de una central hidroeléctrica, un parque eólico, una central fotovoltaica, una termosolar, una térmica o una nuclear? Este juego recoge 110 preguntas sobre las seis centrales: las cadenas de transformación de energía, el funcionamiento paso a paso, la función de cada componente, y la sostenibilidad, el impacto ambiental y las medidas para reducirlo.",
                    "Hay ocho tipos de preguntas: elige la correcta, verdadero o falso, qué explicación es correcta, encuentra la palabra equivocada de una frase, relaciona, ordena el proceso, encuentra el intruso y completa la cadena de energía. Cada respuesta va acompañada de una explicación breve y, a menudo, de una foto de una central real.",
                    "Se puede jugar de dos maneras. Proyectado en clase, de 1 a 6 equipos: el profesor o la profesora pregunta quién dice cada opción, asigna los equipos y el juego corrige solo. O bien de 1 a 6 alumnos con un solo ordenador, respondiendo por turnos, con rebote, comodín y puntos por rapidez. Pensado para la unidad de las fuentes de energía de 2.º de ESO. La interfaz del juego está en catalán.",
                    "Además, la Zona de estudio («Zona d'estudi») permite que cada alumno estudie solo, sin puntos ni clasificaciones. Hay una ficha de teoría de cada central (cadena de energía, paso a paso, componentes, ventajas e inconvenientes, impacto ambiental), 130 tarjetas de pregunta y respuesta que vuelven a salir si aún no se saben, una práctica con las preguntas del juego que corrige al momento y repite las falladas, y un reto para construir la cadena de energía de cada central.",
                ],
                features=[
                    "110 preguntas de las seis centrales y un bloque para compararlas",
                    "8 tipos de pregunta, con cadenas de energía y «encuentra el error»",
                    "Modo proyectado: el profesor asigna equipos y el juego corrige solo",
                    "Modo grupo: 1-6 jugadores en un ordenador, por turnos, con rebote y comodín",
                    "Zona de estudio para estudiar solo: teoría, tarjetas, práctica y construir la cadena",
                    "Explicación en cada pregunta y fotos de centrales reales",
                    "Gratuito, sin registro y sin anuncios; un solo archivo que funciona sin conexión",
                ],
            ),
            en=dict(
                seo_title="Energia en Cadena — Free power stations and energy game for technology class (ages 13-14)",
                meta="Free quiz game about six kinds of power station: energy transformation chains, how they work step by step, sustainability and environmental impact. Play in teams on the class screen, in groups on one computer, or study alone in the Study Zone.",
                subject="Technology", grade="Ages 13-14",
                lead="Potential, kinetic, mechanical, electrical: follow the energy inside each power station.",
                paragraphs=[
                    "How is energy transformed inside a hydroelectric plant, a wind farm, a solar photovoltaic plant, a solar thermal plant, a fossil-fuel plant or a nuclear plant? This game has 110 questions about the six power stations: energy transformation chains, how each one works step by step, what each component does, and sustainability, environmental impact and the measures that reduce it.",
                    "There are eight question types: pick the right answer, true or false, which explanation is right, find the wrong word in a sentence, match, put the process in order, find the odd one out and complete the energy chain. Every answer comes with a short explanation and, often, a photo of a real power station.",
                    "It can be played in two ways. Projected for the whole class, with 1 to 6 teams: the teacher asks who says each option, assigns the teams and the game marks the answers itself. Or 1 to 6 students on a single computer, taking turns, with rebounds, a joker and points for speed. Designed for the energy sources unit in the second year of secondary school. The game interface is in Catalan.",
                    "There is also a Study Zone («Zona d'estudi») where each student can study alone, with no points or rankings. It has a theory sheet for each power station (energy chain, step by step, components, pros and cons, environmental impact), 130 flashcards that come back if you don't know them yet, a practice mode with the game's questions that marks each answer at once and repeats the ones you got wrong, and a challenge to build the energy chain of each power station.",
                ],
                features=[
                    "110 questions on six power stations, plus a block comparing them",
                    "8 question types, including energy chains and find-the-error",
                    "Projected mode: the teacher assigns teams and the game marks itself",
                    "Group mode: 1-6 players on one computer, taking turns, with rebounds and a joker",
                    "Study Zone for studying alone: theory, flashcards, practice and build-the-chain",
                    "An explanation for every question and photos of real power stations",
                    "Free, no sign-up, no ads; a single file that works offline",
                ],
            ),
        ),
    ),
    dict(
        slug="what-time-is-it", entry="index.html", shot="what-time-is-it", emoji="🕒",
        name="What's the Time?", game_lang="en", related=["verbs-english", "quina-hora-es", "calcuherois"],
        teaches={"ca": "les hores en anglès", "es": "las horas en inglés", "en": "telling the time in English"},
        level={"ca": "Primària 2n-4t", "es": "Primaria 2.º-4.º", "en": "Ages 7-10"},
        c=dict(
            ca=dict(
                seo_title="What's the Time? — Joc per aprendre les hores en anglès",
                meta="Joc gratuït per aprendre les hores en anglès: rellotge analògic interactiu, o'clock, half past i quarter, amb pantalla per al professor. Primària 2n-4t.",
                subject="English", grade="Primària 2n-4t",
                lead="O'clock, half past, quarter to… telling the time, jugant a classe d'anglès.",
                paragraphs=[
                    "Dir l'hora en anglès — \"it's half past three\", \"it's quarter to nine\" — és un contingut clàssic de la classe d'anglès de Primària, i aquest joc el treballa amb un rellotge analògic interactiu que l'alumne pot manipular.",
                    "Té dos modes de joc, per aprendre i per posar-se a prova, i cinc estils de rellotge perquè l'alumnat llegeixi l'hora en qualsevol esfera. La pantalla del professor permet dictar hores a tota la classe des de la pissarra digital.",
                    "És la parella anglesa del joc «Quina hora és?»: els dos junts permeten comparar com es diu l'hora en català i en anglès — dos sistemes ben diferents.",
                ],
                features=[
                    "Rellotge analògic interactiu",
                    "O'clock, half past, quarter past, quarter to",
                    "2 modes: learn i practice",
                    "5 estils de rellotge",
                    "Pantalla del professor per a dictats d'hores",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="What's the Time? — Juego para aprender las horas en inglés",
                meta="Juego gratuito para aprender las horas en inglés: reloj analógico interactivo, o'clock, half past y quarter, con pantalla para el profesor. Primaria 2.º-4.º.",
                subject="English", grade="Primaria 2.º-4.º",
                lead="O'clock, half past, quarter to… telling the time, jugando en clase de inglés.",
                paragraphs=[
                    "Decir la hora en inglés — \"it's half past three\", \"it's quarter to nine\" — es un contenido clásico de la clase de inglés de Primaria, y este juego lo trabaja con un reloj analógico interactivo que el alumno puede manipular.",
                    "Tiene dos modos de juego, para aprender y para ponerse a prueba, y cinco estilos de reloj para que el alumnado lea la hora en cualquier esfera. La pantalla del profesor permite dictar horas a toda la clase desde la pizarra digital.",
                    "Es la pareja inglesa del juego «Quina hora és?»: los dos juntos permiten comparar cómo se dice la hora en catalán y en inglés — dos sistemas bien distintos. El juego está en inglés.",
                ],
                features=[
                    "Reloj analógico interactivo",
                    "O'clock, half past, quarter past, quarter to",
                    "2 modos: learn y practice",
                    "5 estilos de reloj",
                    "Pantalla del profesor para dictados de horas",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="What's the Time? — Free clock game for English learners",
                meta="Free game to practise telling the time in English: interactive analogue clock, o'clock, half past and quarter, with a teacher screen for whole-class dictation. Ages 7-10.",
                subject="English", grade="Ages 7-10",
                lead="O'clock, half past, quarter to… telling the time, through play.",
                paragraphs=[
                    "Telling the time in English — \"it's half past three\", \"it's quarter to nine\" — is a classic of the primary English classroom, and this game practises it with an interactive analogue clock students can drag and set themselves.",
                    "It has two game modes, one to learn and one to test yourself, and five clock styles so learners can read the time on any face. The teacher screen lets you dictate times to the whole class from the interactive whiteboard.",
                    "It is the English twin of «Quina hora és?»: together they let students compare how the time is told in Catalan and in English — two very different systems.",
                ],
                features=[
                    "Interactive analogue clock",
                    "O'clock, half past, quarter past, quarter to",
                    "2 modes: learn and practice",
                    "5 clock styles",
                    "Teacher screen for time dictations",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
    dict(
        slug="verbs-english", entry="index.html", shot="verbquest", emoji="🗡️",
        name="VerbQuest", game_lang="en", related=["what-time-is-it", "ortografia", "aula-acollida"],
        teaches={"ca": "verbs regulars i irregulars en anglès", "es": "verbos regulares e irregulares en inglés", "en": "English regular and irregular verbs"},
        level={"ca": "ESO", "es": "ESO", "en": "Ages 12-16"},
        c=dict(
            ca=dict(
                seo_title="VerbQuest — Joc dels verbs irregulars en anglès",
                meta="Joc gratuït per dominar els verbs regulars i irregulars en anglès: 8 modes de joc, pronunciació britànica amb àudio i transcripció IPA. Per a ESO.",
                subject="English", grade="ESO",
                lead="Go, went, gone: els verbs irregulars en anglès, derrotats un a un.",
                paragraphs=[
                    "La llista de verbs irregulars és el drac que tot estudiant d'anglès ha de vèncer tard o d'hora. VerbQuest la converteix en una missió: vuit modes de joc diferents per treballar els verbs regulars i irregulars des de totes les direccions — reconèixer-los, escriure'ls, escoltar-los i encadenar-los.",
                    "Cada verb es pot escoltar amb pronunciació britànica sintetitzada i inclou la seva transcripció fonètica IPA, de manera que l'alumne no només l'escriu bé: també el diu bé. La interfície es pot posar en català o en anglès.",
                    "Els sis perfils permeten compartir dispositiu a l'aula, i el progrés de cadascú queda desat al navegador. Gratuït i sense registre, com tota la col·lecció.",
                ],
                features=[
                    "Verbs regulars i irregulars en anglès",
                    "8 modes de joc diferents",
                    "Àudio amb pronunciació britànica",
                    "Transcripció fonètica IPA de cada verb",
                    "Interfície en català o en anglès · 6 perfils",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="VerbQuest — Juego de los verbos irregulares en inglés",
                meta="Juego gratuito para dominar los verbos regulares e irregulares en inglés: 8 modos de juego, pronunciación británica con audio y transcripción IPA. Para ESO.",
                subject="English", grade="ESO",
                lead="Go, went, gone: los verbos irregulares en inglés, derrotados uno a uno.",
                paragraphs=[
                    "La lista de verbos irregulares es el dragón que todo estudiante de inglés debe vencer tarde o temprano. VerbQuest la convierte en una misión: ocho modos de juego distintos para trabajar los verbos regulares e irregulares desde todas las direcciones — reconocerlos, escribirlos, escucharlos y encadenarlos.",
                    "Cada verbo se puede escuchar con pronunciación británica sintetizada e incluye su transcripción fonética IPA, de manera que el alumno no solo lo escribe bien: también lo dice bien. La interfaz se puede poner en catalán o en inglés.",
                    "Los seis perfiles permiten compartir dispositivo en el aula, y el progreso de cada uno queda guardado en el navegador. Gratuito y sin registro, como toda la colección.",
                ],
                features=[
                    "Verbos regulares e irregulares en inglés",
                    "8 modos de juego diferentes",
                    "Audio con pronunciación británica",
                    "Transcripción fonética IPA de cada verbo",
                    "Interfaz en catalán o en inglés · 6 perfiles",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="VerbQuest — Free English irregular verbs game",
                meta="Free game to master English regular and irregular verbs: 8 game modes, British pronunciation audio and IPA transcription. For secondary students.",
                subject="English", grade="Ages 12-16",
                lead="Go, went, gone: English irregular verbs, defeated one by one.",
                paragraphs=[
                    "The irregular verbs list is the dragon every English learner must slay sooner or later. VerbQuest turns it into a quest: eight different game modes to work on regular and irregular verbs from every direction — recognise them, write them, listen to them and chain them.",
                    "Every verb can be heard with synthesised British pronunciation and includes its IPA phonetic transcription, so students don't just write it right: they say it right. The interface can be set to Catalan or English.",
                    "Six profiles allow device sharing in the classroom, and everyone's progress is stored in the browser. Free and sign-up-free, like the whole collection.",
                ],
                features=[
                    "English regular and irregular verbs",
                    "8 different game modes",
                    "British pronunciation audio",
                    "IPA phonetic transcription of every verb",
                    "Interface in Catalan or English · 6 profiles",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
    dict(
        slug="adjectivia", entry="index.html", shot="adjectivia", emoji="🦉",
        name="Adjectivia", game_lang="en", related=["verbs-english", "what-time-is-it", "euroexplora"],
        teaches={"ca": "adjectius i emocions en anglès", "es": "adjetivos y emociones en inglés", "en": "English adjectives and feelings"},
        level={"ca": "1r-2n ESO", "es": "1º-2º ESO", "en": "Ages 12-14"},
        c=dict(
            ca=dict(
                seo_title="Adjectivia — Joc d'adjectius i emocions en anglès",
                meta="Joc gratuït per aprendre els adjectius i les emocions en anglès: 9 modes de joc per a 1-6 jugadors a la pissarra, amb trofeus i ajuda en català. Per a l'ESO, sense registre.",
                subject="English", grade="1r-2n ESO",
                lead="Happy, furious, thrilled: els adjectius i les emocions en anglès, jugats a la pissarra.",
                paragraphs=[
                    "Adjectivia està pensat per jugar a classe, amb la pissarra digital, de manera que d'un a sis alumnes s'alternen davant de la classe. Hi ha nou modes de joc: l'Escala Daurada de 15 preguntes amb cinc comodins (50:50, preguntar a la classe, trucar a un company, canviar la pregunta i segona oportunitat), Memory, Match-Up, Cares d'emocions, Frases per completar, Ronda ràpida, Hot Seat per practicar l'expressió oral, Globus i un Banc de paraules amb fitxes.",
                    "El vocabulari té 387 adjectius organitzats en 14 temes — emocions, personalitat, aspecte, mida, sentits, colors, temps… — amb definició en anglès, frase d'exemple, sinònims, oposats i tres nivells. Les emocions es treballen amb cares il·lustrades, i un botó permet veure la traducció al català quan cal.",
                    "Cada perfil desa els jugadors amb nom i avatar propis, punts d'experiència, set rangs i setze trofeus, i al final de cada partida hi ha un podi i la llista de paraules a repassar. Gratuït i sense registre, com tota la col·lecció.",
                ],
                features=[
                    "387 adjectius i emocions en 14 temes",
                    "9 modes de joc pensats per a la pissarra",
                    "De 1 a 6 jugadors amb noms i avatars editables",
                    "Cinc comodins a l'Escala Daurada",
                    "Cares d'emocions, pronunciació i ajuda en català",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="Adjectivia — Juego de adjetivos y emociones en inglés",
                meta="Juego gratuito para aprender los adjetivos y las emociones en inglés: 9 modos de juego para 1-6 jugadores en la pizarra, con trofeos y ayuda en catalán. Para ESO, sin registro.",
                subject="English", grade="1º-2º ESO",
                lead="Happy, furious, thrilled: los adjetivos y las emociones en inglés, jugados en la pizarra.",
                paragraphs=[
                    "Adjectivia está pensado para jugar en clase con la pizarra digital, de modo que de uno a seis alumnos se turnan delante de la clase. Hay nueve modos de juego: la Escalera Dorada de 15 preguntas con cinco comodines (50:50, preguntar a la clase, llamar a un compañero, cambiar la pregunta y segunda oportunidad), Memory, Match-Up, Caras de emociones, Frases para completar, Ronda rápida, Hot Seat para practicar la expresión oral, Globos y un Banco de palabras con fichas.",
                    "El vocabulario tiene 387 adjetivos organizados en 14 temas — emociones, personalidad, aspecto, tamaño, sentidos, colores, tiempo… — con definición en inglés, frase de ejemplo, sinónimos, opuestos y tres niveles. Las emociones se trabajan con caras ilustradas, y un botón permite ver la traducción al catalán cuando hace falta.",
                    "Cada perfil guarda a los jugadores con nombre y avatar propios, puntos de experiencia, siete rangos y dieciséis trofeos, y al final de cada partida hay un podio y la lista de palabras para repasar. Gratuito y sin registro, como toda la colección.",
                ],
                features=[
                    "387 adjetivos y emociones en 14 temas",
                    "9 modos de juego pensados para la pizarra",
                    "De 1 a 6 jugadores con nombres y avatares editables",
                    "Cinco comodines en la Escalera Dorada",
                    "Caras de emociones, pronunciación y ayuda en catalán",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="Adjectivia — Free English adjectives and feelings game",
                meta="Free game to learn English adjectives and feelings: 9 game modes for 1-6 players on the whiteboard, with trophies and Catalan help. For secondary students, no sign-up.",
                subject="English", grade="Ages 12-14",
                lead="Happy, furious, thrilled: English adjectives and feelings, played on the whiteboard.",
                paragraphs=[
                    "Adjectivia is made to be played in class on the digital whiteboard, with one to six students taking turns in front of the class. There are nine game modes: the 15-question Golden Ladder with five lifelines (50:50, ask the class, phone a friend, swap the question and double chance), Memory, Match-Up, Emotion Faces, Sentence Gap, Speed Round, Hot Seat for speaking practice, Balloon Pop and a Word Bank with flashcards.",
                    "The vocabulary has 387 adjectives in 14 topics — feelings, personality, appearance, size, senses, colours, time… — each with an English definition, an example sentence, synonyms, opposites and three levels. Feelings are practised with illustrated faces, and a button shows the Catalan translation when it is needed.",
                    "Every profile saves its players with their own names and avatars, experience points, seven ranks and sixteen trophies, and every game ends with a podium and a list of words to review. Free and sign-up-free, like the whole collection.",
                ],
                features=[
                    "387 adjectives and feelings in 14 topics",
                    "9 game modes designed for the whiteboard",
                    "1 to 6 players with editable names and avatars",
                    "Five lifelines in the Golden Ladder",
                    "Emotion faces, pronunciation and Catalan help",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
    dict(
        slug="whos-the-suspect", entry="Whos-the-Suspect.html", shot="whos-the-suspect", emoji="🕵️",
        name="Who's the Suspect?", game_lang="en", related=["adjectivia", "verbs-english"],
        teaches={"ca": "descriure persones en anglès: aspecte, roba i emocions", "es": "describir personas en inglés: aspecto, ropa y emociones", "en": "describing people in English: appearance, clothes and feelings"},
        level={"ca": "Primària 5è-6è", "es": "Primaria 5.º-6.º", "en": "Primary 5-6"},
        c=dict(
            ca=dict(
                seo_title="Who's the Suspect? — Joc d'anglès per descriure persones (5è-6è de primària)",
                meta="Joc gratuït d'anglès per descriure persones: aspecte, roba i emocions. 4 jocs (Who is it?, Who's who?, Describe i WANTED amb veu britànica), glossari i flashcards. De 1 a 6 jugadors per torns a la pissarra.",
                subject="English", grade="Primària 5è-6è",
                lead="Look, listen, describe: troba el sospitós i descriu persones en anglès.",
                paragraphs=[
                    "Who's the Suspect? treballa el vocabulari i les frases per descriure persones en anglès: l'aspecte (cabell, ulleres, barba, pigues), la roba i les emocions. Els personatges són il·lustracions pròpies, i cada descripció identifica una sola persona entre les opcions.",
                    "Hi ha quatre jocs que es poden triar o barrejar, en tres nivells. A Who is it? es llegeix o s'escolta una descripció i es tria la persona entre quatre; a Who's who? entre vuit. A Describe es veu una persona i s'ha de triar la frase correcta a cada fila. A WANTED un testimoni descriu el lladre d'un delicte divertit i inofensiu —un cartell, una veu britànica, música de tensió i una escena de presó— i s'ha de trobar qui és el culpable.",
                    "El joc és per torns: d'1 a 6 jugadors, amb noms editables, punts, ratxes i preguntes daurades, pensat per jugar a classe a la pissarra digital. També inclou un glossari amb pictogrames i unes flashcards per repassar el vocabulari. Gratuït i sense registre, com tota la col·lecció.",
                ],
                features=[
                    "4 jocs: Who is it?, Who's who?, Describe i WANTED",
                    "Veu en anglès britànic amb control de velocitat i pausa",
                    "18 delictes divertits i inofensius a WANTED, amb cartell i presó",
                    "Glossari amb pictogrames i flashcards",
                    "De 1 a 6 jugadors per torns, amb noms editables, a la pissarra digital",
                    "Gratuït, sense registre i sense anuncis; un sol fitxer que funciona sense connexió",
                ],
            ),
            es=dict(
                seo_title="Who's the Suspect? — Juego de inglés para describir personas (5.º-6.º de primaria)",
                meta="Juego gratuito de inglés para describir personas: aspecto, ropa y emociones. 4 juegos (Who is it?, Who's who?, Describe y WANTED con voz británica), glosario y flashcards. De 1 a 6 jugadores por turnos en la pizarra.",
                subject="English", grade="Primaria 5.º-6.º",
                lead="Look, listen, describe: encuentra al sospechoso y describe personas en inglés.",
                paragraphs=[
                    "Who's the Suspect? trabaja el vocabulario y las frases para describir personas en inglés: el aspecto (pelo, gafas, barba, pecas), la ropa y las emociones. Los personajes son ilustraciones propias, y cada descripción identifica a una sola persona entre las opciones.",
                    "Hay cuatro juegos que se pueden elegir o mezclar, en tres niveles. En Who is it? se lee o se escucha una descripción y se elige a la persona entre cuatro; en Who's who? entre ocho. En Describe se ve a una persona y hay que elegir la frase correcta en cada fila. En WANTED un testigo describe al ladrón de un delito divertido e inofensivo —un cartel, una voz británica, música de tensión y una escena de cárcel— y hay que encontrar al culpable.",
                    "El juego es por turnos: de 1 a 6 jugadores, con nombres editables, puntos, rachas y preguntas doradas, pensado para jugar en clase en la pizarra digital. También incluye un glosario con pictogramas y unas flashcards para repasar el vocabulario. Gratuito y sin registro, como toda la colección.",
                ],
                features=[
                    "4 juegos: Who is it?, Who's who?, Describe y WANTED",
                    "Voz en inglés británico con control de velocidad y pausa",
                    "18 delitos divertidos e inofensivos en WANTED, con cartel y cárcel",
                    "Glosario con pictogramas y flashcards",
                    "De 1 a 6 jugadores por turnos, con nombres editables, en la pizarra digital",
                    "Gratuito, sin registro y sin anuncios; un solo archivo que funciona sin conexión",
                ],
            ),
            en=dict(
                seo_title="Who's the Suspect? — Free English game for describing people (Primary 5-6)",
                meta="Free English game for describing people: appearance, clothes and feelings. 4 games (Who is it?, Who's who?, Describe and WANTED with a British voice), glossary and flashcards. 1 to 6 players taking turns on the whiteboard.",
                subject="English", grade="Primary 5-6",
                lead="Look, listen, describe: find the suspect and describe people in English.",
                paragraphs=[
                    "Who's the Suspect? practises the vocabulary and sentences for describing people in English: appearance (hair, glasses, beard, freckles), clothes and feelings. The characters are original illustrations, and every description picks out exactly one person among the options.",
                    "There are four games that can be chosen or mixed, at three levels. In Who is it? you read or hear a description and choose the person among four; in Who's who? among eight. In Describe you see a person and choose the right sentence in each row. In WANTED a witness describes the thief in a funny, harmless crime — with a poster, a British voice, tension music and a jail scene — and you have to find the culprit.",
                    "The game is played in turns: 1 to 6 players, with editable names, points, streaks and golden questions, made for the digital whiteboard in class. It also has a glossary with pictograms and flashcards to review the vocabulary. Free and sign-up-free, like the whole collection.",
                ],
                features=[
                    "4 games: Who is it?, Who's who?, Describe and WANTED",
                    "British English voice with speed and pause controls",
                    "18 funny, harmless crimes in WANTED, with a poster and a jail scene",
                    "Glossary with pictograms and flashcards",
                    "1 to 6 players taking turns, with editable names, on the whiteboard",
                    "Free, no sign-up, no ads; a single file that works offline",
                ],
            ),
        ),
    ),
    dict(
        slug="biblioteca-magica", entry="src/index.html", shot="biblioteca-magica", emoji="📚",
        name="Biblioteca màgica", game_lang="ca", related=["ortografia", "lletra-a-lletra", "adjectivia"],
        teaches={"ca": "lectura i vocabulari mitjançant contes populars", "es": "lectura y vocabulario mediante cuentos populares", "en": "reading and vocabulary through popular tales"},
        level={"ca": "1r-2n ESO", "es": "1º-2º ESO", "en": "Ages 12-14"},
        c=dict(
            ca=dict(
                seo_title="Biblioteca màgica — Joc de lectura i vocabulari amb contes populars",
                meta="Joc gratuït per practicar la lectura i el vocabulari mitjançant contes populars en català, en tres nivells, amb veu, cartes per col·leccionar i reptes. Per a 1r i 2n d'ESO, sense registre.",
                subject="Lectura", grade="1r-2n ESO",
                lead="Practica la lectura i el vocabulari mitjançant contes populars, en una biblioteca màgica en 3D.",
                paragraphs=[
                    "Biblioteca màgica és un joc per practicar la lectura i el vocabulari mitjançant contes populars. Cada capítol d'un conte clàssic en domini públic —ara, Alícia al País de les Meravelles i Alícia a l'altra banda del mirall (Lewis Carroll), El Príncep Feliç i altres contes (Oscar Wilde), Contes perquè sí i Històries de la jungla (Rudyard Kipling), La Dorothy i el mag d'Oz (L. Frank Baum) i Peter Pan i la Wendy (J. M. Barrie), L'illa del tresor (R. L. Stevenson), En Pinotxo, el titella de fusta (Carlo Collodi), Una nadala de fantasmes (Charles Dickens), Anna de les Teules Verdes (L. M. Montgomery), El jardí amagat (Frances Hodgson Burnett) i La reina de les neus i altres contes (Hans Christian Andersen)— es pot llegir en català en tres nivells (Prudent, Valent i Temerari): la mateixa història, amb frases més senzilles o amb un lèxic més ric segons el lector.",
                    "Les paraules difícils, les frases fetes i els jocs de paraules del text van marcats: en tocar-les es desa una carta col·leccionable amb la definició, un sinònim i un exemple. Les cartes es guarden en un àlbum, dins la biblioteca 3D, i cada capítol acaba amb un repte de preguntes i d'aparellar paraules.",
                    "El text es pot escoltar amb veu sintètica en català, amb veu femenina o masculina. Funciona al navegador, sense registre ni anuncis, i el progrés es desa al mateix dispositiu. Els textos, les adaptacions, el glossari, les cartes i el disseny són obra original de Robert Potau Nuñez i tenen tots els drets reservats: se'n pot jugar lliurement, però no copiar, redistribuir ni reutilitzar sense permís (vegeu els Termes d'ús).",
                ],
                features=[
                    "Contes populars en català, en tres nivells de lectura",
                    "Veu en català per escoltar cada paràgraf",
                    "Més de 4.000 cartes de vocabulari i frases fetes per col·leccionar",
                    "Repte de comprensió i d'aparellar paraules a cada capítol",
                    "Biblioteca en 3D amb àlbum de cartes",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="Biblioteca màgica — Juego de lectura y vocabulario con cuentos populares",
                meta="Juego gratuito para practicar la lectura y el vocabulario mediante cuentos populares en catalán, en tres niveles, con voz, cartas coleccionables y retos. Para 1.º y 2.º de ESO, sin registro.",
                subject="Lectura", grade="1º-2º ESO",
                lead="Practica la lectura y el vocabulario mediante cuentos populares, en una biblioteca mágica en 3D.",
                paragraphs=[
                    "Biblioteca màgica es un juego para practicar la lectura y el vocabulario mediante cuentos populares. Cada capítulo de un cuento clásico de dominio público —por ahora, Alicia en el País de las Maravillas y A través del espejo (Lewis Carroll), El príncipe feliz y otros cuentos (Oscar Wilde), los Just So Stories y El libro de la selva (Rudyard Kipling), El maravilloso mago de Oz (L. Frank Baum) y Peter Pan y Wendy (J. M. Barrie), La isla del tesoro (R. L. Stevenson), Pinocho (Carlo Collodi), Canción de Navidad (Charles Dickens), Ana de las Tejas Verdes (L. M. Montgomery), El jardín secreto (Frances Hodgson Burnett) y La reina de las nieves y otros cuentos (Hans Christian Andersen)— se puede leer en catalán en tres niveles (Prudente, Valiente y Temerario): la misma historia, con frases más sencillas o con un léxico más rico según el lector.",
                    "Las palabras difíciles, las frases hechas y los juegos de palabras del texto están marcados: al tocarlos se guarda una carta coleccionable con la definición, un sinónimo y un ejemplo. Las cartas se guardan en un álbum, dentro de la biblioteca 3D, y cada capítulo termina con un reto de preguntas y de emparejar palabras.",
                    "El texto se puede escuchar con voz sintética en catalán, femenina o masculina. Funciona en el navegador, sin registro ni anuncios, y el progreso se guarda en el mismo dispositivo. Los textos, las adaptaciones, el glosario, las cartas y el diseño son obra original de Robert Potau Nuñez y tienen todos los derechos reservados: se puede jugar libremente, pero no copiar, redistribuir ni reutilizar sin permiso (véanse los Términos de uso).",
                ],
                features=[
                    "Cuentos populares en catalán, en tres niveles de lectura",
                    "Voz en catalán para escuchar cada párrafo",
                    "Más de 4.000 cartas de vocabulario y frases hechas para coleccionar",
                    "Reto de comprensión y de emparejar palabras en cada capítulo",
                    "Biblioteca en 3D con álbum de cartas",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="Biblioteca màgica — Free reading and vocabulary game with popular tales",
                meta="Free game to practise reading and vocabulary through popular tales in Catalan, in three levels, with voice, collectible cards and challenges. For secondary students, no sign-up.",
                subject="Reading", grade="Ages 12-14",
                lead="Practise reading and vocabulary through popular tales, in a magic 3D library.",
                paragraphs=[
                    "Biblioteca màgica is a game for practising reading and vocabulary through popular tales. Each chapter of a public-domain classic tale — for now, Alice's Adventures in Wonderland and Through the Looking-Glass (Lewis Carroll), The Happy Prince and Other Tales (Oscar Wilde), the Just So Stories and The Jungle Book (Rudyard Kipling), The Wonderful Wizard of Oz (L. Frank Baum), Peter and Wendy (J. M. Barrie), Treasure Island (R. L. Stevenson), Pinocchio (Carlo Collodi), A Christmas Carol (Charles Dickens), Anne of Green Gables (L. M. Montgomery), The Secret Garden (Frances Hodgson Burnett) and The Snow Queen and other tales (Hans Christian Andersen) — can be read in Catalan at three levels (Cautious, Brave and Daring): the same story, with simpler sentences or richer vocabulary depending on the reader.",
                    "Difficult words, set phrases and puns in the text are highlighted: tapping them saves a collectible card with a definition, a synonym and an example. The cards go into an album inside the 3D library, and every chapter ends with a quiz and a word-matching challenge.",
                    "The text can be listened to in a synthetic Catalan voice, female or male. It runs in the browser with no sign-up and no ads, and progress is saved on the same device. The texts, adaptations, glossary, cards and design are original work by Robert Potau Nuñez with all rights reserved: the game is free to play, but may not be copied, redistributed or reused without permission (see the Terms of Use).",
                ],
                features=[
                    "Popular tales in Catalan, at three reading levels",
                    "Catalan voice to listen to every paragraph",
                    "4,000+ vocabulary and set-phrase cards to collect",
                    "Comprehension and word-matching challenge in each chapter",
                    "3D library with a card album",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
    dict(
        slug="canvi-dunitat", entry="index.html", shot="canvi-dunitat", emoji="📏", wip=True,
        name="Canvi d'Unitat", game_lang="ca", related=["calcuherois", "geometria", "fraccions"],
        teaches={"ca": "unitats de mesura i canvis d'unitat", "es": "unidades de medida y cambios de unidad", "en": "units of measurement and unit conversions"},
        level={"ca": "1r ESO", "es": "1º ESO", "en": "Ages 12-13"},
        c=dict(
            ca=dict(
                seo_title="Canvi d'Unitat — Joc d'unitats de mesura i conversions",
                meta="Joc gratuït per practicar les unitats de mesura (longitud, massa, capacitat, superfície i volum) amb escales, conversions i problemes reals. Per a 1r d'ESO, sense registre.",
                subject="Matemàtiques", grade="1r ESO",
                lead="Longitud, massa, capacitat, superfície i volum: canvia d'unitat multiplicant i dividint per 10, 100 i 1 000.",
                paragraphs=[
                    "Canvi d'Unitat ajuda l'alumnat de 1r d'ESO a dominar els canvis d'unitat. Cada exercici mostra una escala d'unitats on es veu pas a pas com el número es multiplica o es divideix per 10 (longitud, massa i capacitat), per 100 (superfície) o per 1 000 (volum).",
                    "Hi ha tres tipus d'exercici: escales (quin factor cal aplicar, quina unitat falta), conversions directes i problemes reals, com ara «la Paula vol caminar 1 km, quants metres ha de caminar?». També es treballa l'equivalència entre capacitat i volum (1 L = 1 dm³).",
                    "Té set modes de joc: Clàssic, Contrarellotge, Vides, Repte Progressiu, Boss Fight, Mode Cadena i Duel per a dos jugadors, amb punts d'experiència, rangs i trofeus. Cada pregunta té una pista amb l'escala i, en acabar, una explicació del procés. Gratuït i sense registre.",
                ],
                features=[
                    "5 magnituds: longitud, massa, capacitat, superfície i volum",
                    "Escales que mostren com es multiplica o es divideix per 10, 100 o 1 000",
                    "Conversions i problemes reals amb decimals",
                    "7 modes de joc, entre els quals Boss Fight i Duel",
                    "Pista amb l'escala i explicació després de cada resposta",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="Canvi d'Unitat — Juego de unidades de medida y conversiones",
                meta="Juego gratuito para practicar las unidades de medida (longitud, masa, capacidad, superficie y volumen) con escaleras, conversiones y problemas reales. Para 1º de ESO, sin registro.",
                subject="Matemáticas", grade="1º ESO",
                lead="Longitud, masa, capacidad, superficie y volumen: cambia de unidad multiplicando y dividiendo por 10, 100 y 1 000.",
                paragraphs=[
                    "Canvi d'Unitat ayuda al alumnado de 1º de ESO a dominar los cambios de unidad. Cada ejercicio muestra una escalera de unidades donde se ve paso a paso cómo el número se multiplica o se divide por 10 (longitud, masa y capacidad), por 100 (superficie) o por 1 000 (volumen).",
                    "Hay tres tipos de ejercicio: escaleras (qué factor aplicar, qué unidad falta), conversiones directas y problemas reales, como «Paula quiere caminar 1 km, ¿cuántos metros tiene que caminar?». También se trabaja la equivalencia entre capacidad y volumen (1 L = 1 dm³).",
                    "Tiene siete modos de juego: Clásico, Contrarreloj, Vidas, Reto Progresivo, Boss Fight, Modo Cadena y Duelo para dos jugadores, con puntos de experiencia, rangos y trofeos. Cada pregunta tiene una pista con la escalera y, al acabar, una explicación del proceso. Gratuito y sin registro.",
                ],
                features=[
                    "5 magnitudes: longitud, masa, capacidad, superficie y volumen",
                    "Escaleras que muestran cómo se multiplica o se divide por 10, 100 o 1 000",
                    "Conversiones y problemas reales con decimales",
                    "7 modos de juego, entre ellos Boss Fight y Duelo",
                    "Pista con la escalera y explicación tras cada respuesta",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="Canvi d'Unitat — Free units of measurement and conversions game",
                meta="Free game to practise units of measurement (length, mass, capacity, area and volume) with ladders, conversions and real-life problems. For ages 12-13, no sign-up. In Catalan.",
                subject="Mathematics", grade="Ages 12-13",
                lead="Length, mass, capacity, area and volume: change units by multiplying and dividing by 10, 100 and 1,000.",
                paragraphs=[
                    "Canvi d'Unitat helps first-year secondary students master unit conversions. Every exercise shows a ladder of units so you can see, step by step, how the number is multiplied or divided by 10 (length, mass and capacity), by 100 (area) or by 1,000 (volume).",
                    "There are three kinds of exercise: ladders (which factor to apply, which unit is missing), direct conversions and real-life problems such as “Paula wants to walk 1 km, how many metres is that?”. Capacity and volume equivalences are practised too (1 L = 1 dm³).",
                    "It has seven game modes: Classic, Time Attack, Lives, Progressive Challenge, Boss Fight, Chain Mode and a two-player Duel, with experience points, ranks and trophies. Every question has a ladder hint and an explanation afterwards. Free and sign-up-free. The game itself is in Catalan.",
                ],
                features=[
                    "5 quantities: length, mass, capacity, area and volume",
                    "Ladders showing how to multiply or divide by 10, 100 or 1,000",
                    "Conversions and real-life problems with decimals",
                    "7 game modes, including Boss Fight and Duel",
                    "Ladder hint and an explanation after each answer",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
    dict(
        slug="llei-ohm", entry="index.html", shot="llei-ohm", emoji="💡", wip=True,
        name="Que es faci la llum!", game_lang="ca", related=["energia-en-cadena", "eines-del-taller", "vistes"],
        teaches={"ca": "circuits elèctrics i llei d'Ohm", "es": "circuitos eléctricos y ley de Ohm", "en": "electric circuits and Ohm's law"},
        level={"ca": "2n ESO", "es": "2º ESO", "en": "Ages 13-14"},
        c=dict(
            ca=dict(
                seo_title="Que es faci la llum! — Joc de circuits elèctrics i llei d'Ohm",
                meta="Joc gratuït en català per aprendre els símbols elèctrics, muntar circuits i calcular voltatge, intensitat, resistència i potència. 2n d'ESO, sense registre.",
                subject="Tecnologia", grade="2n ESO",
                lead="L'institut s'ha quedat a les fosques: arregla els circuits i encén els llums, espai per espai.",
                paragraphs=[
                    "Que es faci la llum! repassa la unitat del circuit elèctric de 2n d'ESO. L'edifici té nou espais, i cada finestra s'encén quan l'alumne domina un tema: símbols, muntatge de circuits, magnituds, llei d'Ohm, potència, sèrie i paral·lel, avaries i la factura de la llum.",
                    "Al taller es passa del text a l'esquema col·locant els components al seu lloc. Al laboratori es mouen la pila i la resistència i es veu com canvien la intensitat i la llum de la bombeta. Als càlculs cal triar la fórmula, escriure el resultat i posar-hi la unitat.",
                    "Cada espai té tres nivells, i cada resposta porta una explicació curta. Al final de la partida es poden practicar només els errors. El joc encara és en construcció, però ja s'hi pot jugar.",
                ],
                features=["9 espais amb 3 nivells cadascun", "Muntatge de circuits en sèrie, en paral·lel i mixtos", "Banc de proves amb pila, resistència i bombeta", "Càlculs en tres passos: fórmula, resultat i unitat", "Repàs dels errors i resum de la teoria", "Gratuït, sense registre i sense anuncis"],
            ),
            es=dict(
                seo_title="Que es faci la llum! — Juego de circuitos eléctricos y ley de Ohm",
                meta="Juego gratuito en catalán para aprender los símbolos eléctricos, montar circuitos y calcular voltaje, intensidad, resistencia y potencia. 2º de ESO, sin registro.",
                subject="Tecnología", grade="2º ESO",
                lead="El instituto se ha quedado a oscuras: arregla los circuitos y enciende las luces, espacio a espacio.",
                paragraphs=[
                    "Que es faci la llum! repasa la unidad del circuito eléctrico de 2º de ESO. El edificio tiene nueve espacios, y cada ventana se enciende cuando el alumno domina un tema: símbolos, montaje de circuitos, magnitudes, ley de Ohm, potencia, serie y paralelo, averías y la factura de la luz.",
                    "En el taller se pasa del texto al esquema colocando los componentes en su sitio. En el laboratorio se mueven la pila y la resistencia y se ve cómo cambian la intensidad y la luz de la bombilla. En los cálculos hay que elegir la fórmula, escribir el resultado y poner la unidad.",
                    "Cada espacio tiene tres niveles, y cada respuesta lleva una explicación corta. Al final de la partida se pueden practicar solo los errores. El juego está en catalán y todavía en construcción, pero ya se puede jugar.",
                ],
                features=["9 espacios con 3 niveles cada uno", "Montaje de circuitos en serie, en paralelo y mixtos", "Banco de pruebas con pila, resistencia y bombilla", "Cálculos en tres pasos: fórmula, resultado y unidad", "Repaso de los errores y resumen de la teoría", "Gratuito, sin registro y sin anuncios"],
            ),
            en=dict(
                seo_title="Que es faci la llum! — Free electric circuits and Ohm's law game",
                meta="Free game in Catalan to learn circuit symbols, build circuits and work out voltage, current, resistance and power. For ages 13-14, no sign-up.",
                subject="Technology", grade="Ages 13-14",
                lead="The school is in the dark: fix the circuits and turn the lights on, room by room.",
                paragraphs=[
                    "Que es faci la llum! (Let there be light!) covers the electric circuit unit for ages 13-14. The building has nine rooms, and each window lights up when the student masters a topic: symbols, building circuits, quantities, Ohm's law, power, series and parallel, faults and the electricity bill.",
                    "In the workshop, students turn a text into a circuit diagram by placing each component. In the lab they change the battery and the resistance and see how the current and the bulb react. In the calculations they choose the formula, write the result and add the unit.",
                    "Every room has three levels, and every answer comes with a short explanation. At the end of a round students can practise only their mistakes. The game is in Catalan and still under construction, but it can already be played.",
                ],
                features=["9 rooms with 3 levels each", "Build series, parallel and mixed circuits", "Test bench with battery, resistor and bulb", "Calculations in three steps: formula, result and unit", "Practise your mistakes and review the theory", "Free, no sign-up, no ads"],
            ),
        ),
    ),
    dict(
        slug="sprechen-sie-deutsch", entry="index.html", shot="sprechen-sie-deutsch", emoji="🚇", wip=True,
        name="Sprechen Sie Deutsch?", game_lang="ca", related=["adjectivia", "verbs-english", "aula-acollida"],
        teaches={"ca": "alemany, nivell A1", "es": "alemán, nivel A1", "en": "German, level A1"},
        level={"ca": "1r-2n ESO", "es": "1º-2º ESO", "en": "Ages 12-14"},
        c=dict(
            ca=dict(
                seo_title="Sprechen Sie Deutsch? — Joc per aprendre alemany en català",
                meta="Joc gratuït en català per començar a aprendre alemany: vocabulari amb dibuixos i so, articles, verbs, preposicions, frases fetes i pronunciació. 1r i 2n d'ESO.",
                subject="Alemany", grade="1r-2n ESO",
                lead="Aprèn alemany viatjant per un mapa de metro: a cada parada, una cosa nova.",
                paragraphs=[
                    "Sprechen Sie Deutsch? és un joc per començar a aprendre alemany des del català. Té tres línies de metro: paraules, gramàtica i conversa. La línia de paraules té dotze temes, com ara la classe, la família, el menjar o la ciutat, amb dibuix, article, plural i una frase d'exemple.",
                    "La línia de gramàtica treballa els articles der, die i das, els verbs sein i haben, el present, l'acusatiu, la negació, les preposicions, l'ordre de la frase i els verbs modals. La de conversa ensenya a saludar, presentar-se, comprar i demanar ajuda, i també frases fetes i sons difícils.",
                    "Totes les paraules i frases tenen àudio gravat amb una veu sintètica de dona i una d'home. Cada estació té tres nivells i es poden repassar només els errors. El joc encara és en construcció, però ja s'hi pot jugar.",
                ],
                features=["194 paraules amb dibuix, article, plural i frase", "Àudio amb veu de dona i d'home", "9 temes de gramàtica amb la regla explicada", "Converses, frases fetes i sons difícils", "3 nivells i repàs dels errors", "Gratuït, sense registre i sense anuncis"],
            ),
            es=dict(
                seo_title="Sprechen Sie Deutsch? — Juego para aprender alemán desde el catalán",
                meta="Juego gratuito en catalán para empezar a aprender alemán: vocabulario con dibujos y sonido, artículos, verbos, preposiciones, frases hechas y pronunciación. 1º y 2º de ESO.",
                subject="Alemán", grade="1º-2º ESO",
                lead="Aprende alemán viajando por un mapa de metro: en cada parada, algo nuevo.",
                paragraphs=[
                    "Sprechen Sie Deutsch? es un juego para empezar a aprender alemán desde el catalán. Tiene tres líneas de metro: palabras, gramática y conversación. La línea de palabras tiene doce temas, como la clase, la familia, la comida o la ciudad, con dibujo, artículo, plural y una frase de ejemplo.",
                    "La línea de gramática trabaja los artículos der, die y das, los verbos sein y haben, el presente, el acusativo, la negación, las preposiciones, el orden de la frase y los verbos modales. La de conversación enseña a saludar, presentarse, comprar y pedir ayuda, y también frases hechas y sonidos difíciles.",
                    "Todas las palabras y frases tienen audio grabado con una voz sintética de mujer y una de hombre. Cada estación tiene tres niveles y se pueden repasar solo los errores. Los menús están en catalán. El juego está en construcción, pero ya se puede jugar.",
                ],
                features=["194 palabras con dibujo, artículo, plural y frase", "Audio con voz de mujer y de hombre", "9 temas de gramática con la regla explicada", "Conversaciones, frases hechas y sonidos difíciles", "3 niveles y repaso de los errores", "Gratuito, sin registro y sin anuncios"],
            ),
            en=dict(
                seo_title="Sprechen Sie Deutsch? — Free beginner German game in Catalan",
                meta="Free game to start learning German from Catalan: vocabulary with pictures and sound, articles, verbs, prepositions, idioms and pronunciation. Ages 12-14.",
                subject="German", grade="Ages 12-14",
                lead="Learn German on an underground map: something new at every stop.",
                paragraphs=[
                    "Sprechen Sie Deutsch? is a game for Catalan speakers who are starting to learn German. It has three underground lines: words, grammar and conversation. The word line has twelve topics, such as the classroom, family, food and the city, with a picture, article, plural and example sentence.",
                    "The grammar line covers the articles der, die and das, the verbs sein and haben, the present tense, the accusative, negation, prepositions, word order and modal verbs. The conversation line teaches greetings, introductions, shopping and asking for help, plus idioms and difficult sounds.",
                    "Every word and sentence has audio recorded with a synthetic female voice and a male one. Each station has three levels, and students can practise only their mistakes. The menus are in Catalan. The game is under construction, but it can already be played.",
                ],
                features=["194 words with picture, article, plural and sentence", "Audio with a female and a male voice", "9 grammar topics with the rule explained", "Conversations, idioms and difficult sounds", "3 levels and practice of your mistakes", "Free, no sign-up, no ads"],
            ),
        ),
    ),
    dict(
        slug="euroexplora", entry="index.html", shot="euroexplora", emoji="🗺️", wip=True,
        name="EuroExplora", game_lang="ca", related=["geometria", "aula-acollida", "quina-hora-es"],
        teaches={"ca": "geografia d'Europa: països, capitals i banderes", "es": "geografía de Europa: países, capitales y banderas", "en": "geography of Europe: countries, capitals and flags"},
        level={"ca": "1r-3r ESO", "es": "1º-3º ESO", "en": "Ages 12-16"},
        c=dict(
            ca=dict(
                seo_title="EuroExplora — Joc de països i capitals d'Europa",
                meta="Joc gratuït per aprendre els països, les capitals i les banderes d'Europa: 46 països, 8 modes de joc, 4 nivells i trofeus. Per a l'ESO, sense registre.",
                subject="Geografia", grade="1r-3r ESO",
                lead="46 països, 46 capitals i totes les banderes d'Europa, apresos jugant.",
                paragraphs=[
                    "Aprendre el mapa d'Europa amb una llista és una feina ingrata. EuroExplora la converteix en partides curtes de preguntes: quina és la capital, de quin país és aquesta bandera i a quin país pertany aquest edifici emblemàtic. Les banderes són les de debò, en format vectorial, i cada capital té el seu símbol reconeixible.",
                    "Hi ha vuit modes de joc per no repetir mai la mateixa sessió: Clàssic al ritme de cadascú, Contrarellotge de 60 segons, Vides, Repte Progressiu de cinc fases, Geo-Velocitat, Per Regions (Balcans, Bàltic, Escandinàvia, Europa Central…), Memòria Visual i Atles Mestre. I quatre nivells que van dels 12 països més coneguts als 46 del continent, així que serveix igual a 1r que a 3r d'ESO.",
                    "Els trofeus, els punts d'experiència i els cinc rangs — d'Aprenent a Mestre del Món — donen un motiu per tornar-hi. Cinc perfils permeten compartir l'ordinador o la tauleta a l'aula, i el progrés de cadascú es desa al navegador. Gratuït i sense registre, com tota la col·lecció.",
                ],
                features=[
                    "46 països d'Europa amb banderes reals",
                    "Capitals, banderes i edificis emblemàtics",
                    "8 modes de joc i 4 nivells de dificultat",
                    "Repte per regions: Balcans, Bàltic, Escandinàvia…",
                    "18 trofeus, rangs i estadístiques · 5 perfils",
                    "Gratuït, sense registre i sense anuncis",
                ],
            ),
            es=dict(
                seo_title="EuroExplora — Juego de países y capitales de Europa",
                meta="Juego gratuito para aprender los países, las capitales y las banderas de Europa: 46 países, 8 modos de juego, 4 niveles y trofeos. Para ESO, sin registro.",
                subject="Geografía", grade="1º-3º ESO",
                lead="46 países, 46 capitales y todas las banderas de Europa, aprendidos jugando.",
                paragraphs=[
                    "Aprenderse el mapa de Europa con una lista es una tarea ingrata. EuroExplora la convierte en partidas cortas de preguntas: cuál es la capital, de qué país es esta bandera y a qué país pertenece este edificio emblemático. Las banderas son las de verdad, en formato vectorial, y cada capital tiene su símbolo reconocible.",
                    "Hay ocho modos de juego para no repetir nunca la misma sesión: Clásico al ritmo de cada uno, Contrarreloj de 60 segundos, Vidas, Reto Progresivo de cinco fases, Geo-Velocidad, Por Regiones (Balcanes, Báltico, Escandinavia, Europa Central…), Memoria Visual y Atlas Maestro. Y cuatro niveles que van de los 12 países más conocidos a los 46 del continente, así que sirve igual en 1º que en 3º de ESO.",
                    "Los trofeos, los puntos de experiencia y los cinco rangos — de Aprendiz a Maestro del Mundo — dan un motivo para volver. Cinco perfiles permiten compartir el ordenador o la tableta en el aula, y el progreso de cada uno se guarda en el navegador. Gratuito y sin registro, como toda la colección.",
                ],
                features=[
                    "46 países de Europa con banderas reales",
                    "Capitales, banderas y edificios emblemáticos",
                    "8 modos de juego y 4 niveles de dificultad",
                    "Reto por regiones: Balcanes, Báltico, Escandinavia…",
                    "18 trofeos, rangos y estadísticas · 5 perfiles",
                    "Gratuito, sin registro y sin anuncios",
                ],
            ),
            en=dict(
                seo_title="EuroExplora — Free Europe countries and capitals game",
                meta="Free game to learn the countries, capitals and flags of Europe: 46 countries, 8 game modes, 4 levels and trophies. For secondary students, no sign-up.",
                subject="Geography", grade="Ages 12-16",
                lead="46 countries, 46 capitals and every flag in Europe, learnt by playing.",
                paragraphs=[
                    "Learning the map of Europe from a list is a thankless job. EuroExplora turns it into short rounds of questions: what is the capital, which country does this flag belong to, and which country is this landmark in. The flags are the real ones, in vector format, and every capital has its own recognisable symbol.",
                    "Eight game modes keep sessions from repeating: Classic at your own pace, a 60-second Time Trial, Lives, a five-phase Progressive Challenge, Geo-Speed, By Region (Balkans, Baltic, Scandinavia, Central Europe…), Visual Memory and Master Atlas. Four difficulty levels run from the 12 best-known countries to all 46 of them, so it works just as well at 12 as at 15.",
                    "Trophies, experience points and five ranks — from Apprentice to Master of the World — give students a reason to come back. Five profiles allow sharing a computer or tablet in class, and everyone's progress is stored in the browser. Free and sign-up-free, like the whole collection.",
                ],
                features=[
                    "46 European countries with real flags",
                    "Capitals, flags and famous landmarks",
                    "8 game modes and 4 difficulty levels",
                    "Region challenges: Balkans, Baltic, Scandinavia…",
                    "18 trophies, ranks and stats · 5 profiles",
                    "Free, no sign-up, no ads",
                ],
            ),
        ),
    ),
]

BY_SLUG = {g["slug"]: g for g in GAMES}

CSS = """
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
@font-face{font-family:'Nunito';font-style:normal;font-weight:400 900;font-display:swap;src:url('/fonts/nunito-400.woff2') format('woff2')}
:root{--ink:#f5edff;--ink-dim:rgba(245,237,255,0.66);--accent:#c792ff;--accent-hot:#9a32ef;--kofi:#29d2ff;--glass:rgba(255,255,255,0.06);--glass-border:rgba(255,255,255,0.14);--radius:22px}
html{scroll-behavior:smooth;background:linear-gradient(180deg,#14082a 0%,#2a0a54 55%,#180a33 100%)}
html,body{color:var(--ink);font-family:'Nunito','Segoe UI',system-ui,sans-serif;line-height:1.6}
body{min-height:100vh}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:820px;margin:0 auto;padding:24px 20px 60px}
.topbar{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:34px;flex-wrap:wrap}
.topbar .nav{display:flex;gap:10px;flex-wrap:wrap}
.topbar a{font-weight:900;font-size:14px;letter-spacing:0.05em;background:var(--glass);border:1px solid var(--glass-border);padding:8px 16px;border-radius:99px;color:var(--ink)}
.topbar a:hover{text-decoration:none;border-color:var(--accent)}
.lang-links{display:flex;gap:6px}
.lang-links a{font-size:12px;font-weight:800;padding:6px 12px;color:var(--ink-dim)}
.lang-links a.active{color:#fff;background:var(--accent-hot);border-color:var(--accent-hot)}
.crumb{font-size:13px;color:var(--ink-dim);margin-bottom:14px}
.crumb a{color:var(--ink-dim)}
h1{font-size:clamp(1.7rem,5vw,2.5rem);font-weight:900;line-height:1.15;margin-bottom:10px}
.lead{font-size:1.12rem;color:var(--ink-dim);margin-bottom:18px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:22px}
.chip{font-size:12.5px;font-weight:800;padding:5px 13px;border-radius:99px;background:var(--glass);border:1px solid var(--glass-border)}
.chip.grade{color:var(--kofi)}
.shot{width:100%;border-radius:var(--radius);border:1px solid var(--glass-border);display:block;margin-bottom:8px}
figure figcaption{font-size:12.5px;color:var(--ink-dim);text-align:center;margin-bottom:22px}
.cta{display:inline-block;font-size:1.15rem;font-weight:900;background:linear-gradient(90deg,var(--accent-hot),var(--accent));color:#fff;padding:14px 38px;border-radius:99px;margin:6px 0 30px;box-shadow:0 6px 24px rgba(154,50,239,0.45)}
.cta:hover{text-decoration:none;filter:brightness(1.1)}
.pdflink{font-weight:800;display:inline-block;margin:-16px 0 22px}
.cta.wip{background:linear-gradient(90deg,#ff9f1c,#f7761f);box-shadow:0 6px 24px rgba(247,118,31,0.45)}
h2{font-size:1.25rem;font-weight:900;margin:26px 0 10px;color:var(--accent)}
p{margin-bottom:14px}
ul.features{list-style:none;margin-bottom:14px}
ul.features li{padding:7px 0 7px 30px;position:relative}
ul.features li::before{content:'✔';position:absolute;left:4px;color:var(--kofi);font-weight:900}
.note{font-size:0.9rem;color:var(--ink-dim);background:var(--glass);border:1px solid var(--glass-border);border-radius:var(--radius);padding:14px 18px;margin:18px 0}
.related{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin:10px 0 26px}
.related a{display:block;background:var(--glass);border:1px solid var(--glass-border);border-radius:16px;padding:14px 16px;color:var(--ink);font-weight:800}
.related a:hover{text-decoration:none;border-color:var(--accent)}
.related a span{display:block;font-size:12px;font-weight:600;color:var(--ink-dim);margin-top:3px}
footer{margin-top:40px;padding-top:20px;border-top:1px solid var(--glass-border);font-size:14px;color:var(--ink-dim);display:flex;flex-wrap:wrap;gap:8px 22px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:18px;margin-top:26px}
.gcard{background:var(--glass);border:1px solid var(--glass-border);border-radius:var(--radius);overflow:hidden;display:flex;flex-direction:column}
.gcard img{width:100%;aspect-ratio:16/10;object-fit:cover;display:block}
.gcard .in{padding:14px 16px 16px;display:flex;flex-direction:column;gap:6px;flex:1}
.gcard h3{font-size:1.05rem;font-weight:900}
.gcard .g{font-size:11.5px;font-weight:800;color:var(--kofi)}
.gcard p{font-size:13.5px;color:var(--ink-dim);margin:0;flex:1}
.gcard .links{display:flex;gap:10px;margin-top:8px}
.gcard .links a{font-weight:800;font-size:13.5px}
"""

GOAT = '<script data-goatcounter="https://robertpotau.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'

def page_url(lang, page):  # page like "jocs/fraccions.html"
    return f"{BASE}/{page}" if lang == "ca" else f"{BASE}/{lang}/{page}"

def hreflang_block(page):
    lines = [f'<link rel="alternate" hreflang="{l}" href="{page_url(l, page)}">' for l in LANGS]
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{page_url("ca", page)}">')
    return "\n".join(lines)

def home_href(lang):
    return "/index.html" if lang == "ca" else f"/{lang}/index.html"

def hub_href(lang):
    return "/jocs/index.html" if lang == "ca" else f"/{lang}/jocs/index.html"

def lang_links(lang, page):
    out = []
    for l in LANGS:
        url = "/" + page if l == "ca" else f"/{l}/" + page
        cls = ' class="active"' if l == lang else ""
        out.append(f'<a href="{url}"{cls}>{l.upper()}</a>')
    return '<div class="lang-links">' + "".join(out) + "</div>"

def head(lang, title, meta, page, ogimg, jsonld_blocks):
    ld = "\n".join(
        '<script type="application/ld+json">\n' + json.dumps(b, ensure_ascii=False, indent=2) + "\n</script>"
        for b in jsonld_blocks
    )
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{meta}">
<link rel="canonical" href="{page_url(lang, page)}">
{hreflang_block(page)}
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#9a32ef">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{meta}">
<meta property="og:image" content="{ogimg}">
<meta property="og:url" content="{page_url(lang, page)}">
<meta name="twitter:card" content="summary_large_image">
{ld}
{GOAT}
<style>{CSS}</style>
</head>
<body>
<div class="wrap">"""

def foot(lang):
    ui = UI[lang]
    return f"""<footer>
  <a href="{home_href(lang)}">{ui["foot_home"]}</a>
  <a href="{hub_href(lang)}">{ui["all_games"]}</a>
  <a href="https://ko-fi.com/robertpotau" data-goatcounter-click="kofi-fitxa">{ui["foot_kofi"]}</a>
</footer>
</div>
</body>
</html>
"""

def fitxa_page(g, lang):
    ui, c = UI[lang], g["c"][lang]
    page = f"jocs/{g['slug']}.html"
    play = f"/games/{g['slug']}/{g['entry']}"
    ogimg = f"{BASE}/screenshots/{g['shot']}.jpg"
    lr = {
        "@context": "https://schema.org",
        "@type": ["WebApplication", "LearningResource"],
        "name": g["name"],
        "url": f"{BASE}/games/{g['slug']}/{g['entry']}",
        "mainEntityOfPage": page_url(lang, page),
        "description": c["meta"],
        "image": ogimg,
        "inLanguage": g["game_lang"],
        "applicationCategory": "EducationalApplication",
        "learningResourceType": "Game",
        "educationalUse": "practice",
        "educationalLevel": g["level"][lang],
        "teaches": g["teaches"][lang],
        "audience": {"@type": "EducationalAudience", "educationalRole": "student"},
        "isAccessibleForFree": True,
        "author": {"@type": "Person", "name": "Robert Potau", "url": BASE + "/"},
    }
    bc = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": ui["crumb_home"], "item": page_url(lang, "index.html")},
            {"@type": "ListItem", "position": 2, "name": ui["crumb_games"], "item": page_url(lang, "jocs/index.html")},
            {"@type": "ListItem", "position": 3, "name": g["name"], "item": page_url(lang, page)},
        ],
    }
    paras = "\n".join(f"<p>{p}</p>" for p in c["paragraphs"])
    feats = "\n".join(f"  <li>{f}</li>" for f in c["features"])
    rel = "\n".join(
        f'  <a href="{("/" if lang == "ca" else f"/{lang}/") + "jocs/" + BY_SLUG[r]["slug"] + ".html"}">'
        f'{BY_SLUG[r]["emoji"]} {BY_SLUG[r]["name"]}<span>{BY_SLUG[r]["c"][lang]["grade"]}</span></a>'
        for r in g["related"]
    )
    pdf_link = ""
    if g.get("pdf"):
        pdf_href = ("/" if lang == "ca" else f"/{lang}/") + f"jocs/{g['slug']}-fitxa.pdf"
        pdf_link = f'<p><a class="pdflink" href="{pdf_href}" data-goatcounter-click="pdf-{g["slug"]}">{ui["pdf"]}</a></p>'
    return head(lang, c["seo_title"], c["meta"], page, ogimg, [lr, bc]) + f"""
<nav class="topbar">
  <div class="nav">
    <a href="{home_href(lang)}">{ui["home"]}</a>
    <a href="{hub_href(lang)}">{ui["all_games"]}</a>
  </div>
  {lang_links(lang, page)}
</nav>
<p class="crumb"><a href="{home_href(lang)}">{ui["crumb_home"]}</a> › <a href="{hub_href(lang)}">{ui["crumb_games"]}</a> › {g["name"]}</p>
<h1>{g["emoji"]} {g["name"]}</h1>
<p class="lead">{c["lead"]}</p>
<div class="chips">
  <span class="chip">{c["subject"]}</span>
  <span class="chip grade">{c["grade"]}</span>
  <span class="chip">{ui["game_in"][g["game_lang"]]}</span>
  <span class="chip">{ui["free"]}</span>
</div>
<figure>
  <a href="{play}" data-goatcounter-click="fitxa-{g['slug']}-shot"><img class="shot" src="/screenshots/{g['shot']}.jpg" alt="{g['name']}" loading="lazy"></a>
  <figcaption>{ui["figcap"]}</figcaption>
</figure>
<a class="cta{" wip" if g.get("wip") else ""}" href="{play}" data-goatcounter-click="fitxa-{g['slug']}-play">{ui["play_wip"] if g.get("wip") else ui["play"]}</a>
{pdf_link}
<h2>{ui["what"]}</h2>
{paras}
<h2>{ui["feats"]}</h2>
<ul class="features">
{feats}
</ul>
<div class="note">{ui["note"]}</div>
<h2>{ui["related"]}</h2>
<div class="related">
{rel}
</div>
""" + foot(lang)

def hub_page(lang):
    ui, hub = UI[lang], HUB[lang]
    page = "jocs/index.html"
    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": hub["coll_name"],
        "url": page_url(lang, page),
        "description": hub["coll_desc"],
        "inLanguage": lang,
        "author": {"@type": "Person", "name": "Robert Potau", "url": BASE + "/"},
    }
    prefix = "/" if lang == "ca" else f"/{lang}/"
    cards = "\n".join(
        f'''  <div class="gcard">
    <a href="{prefix}jocs/{g['slug']}.html"><img src="/screenshots/{g['shot']}.jpg" alt="{g['name']}" loading="lazy"></a>
    <div class="in">
      <span class="g">{g['c'][lang]['grade']}</span>
      <h3>{g['emoji']} {g['name']}</h3>
      <p>{g['c'][lang]['lead']}</p>
      <div class="links">
        <a href="{prefix}jocs/{g['slug']}.html" data-goatcounter-click="hub-fitxa-{g['slug']}">{ui['fitxa']}</a>
        <a href="/games/{g['slug']}/{g['entry']}" data-goatcounter-click="hub-play-{g['slug']}">{ui["jugar_wip"] if g.get("wip") else ui["jugar"]}</a>
      </div>
    </div>
  </div>'''
        for g in GAMES
    )
    return head(lang, hub["title"], hub["meta"], page, f"{BASE}/og-image.png", [ld]) + f"""
<nav class="topbar">
  <div class="nav">
    <a href="{home_href(lang)}">{ui["home"]}</a>
  </div>
  {lang_links(lang, page)}
</nav>
<h1>{hub["h1"]}</h1>
<p class="lead">{hub["lead"]}</p>
<p>{hub["p2"]}</p>
<div class="grid">
{cards}
</div>
<div class="note" style="margin-top:26px">{hub["note"]}</div>
""" + foot(lang)

for lang in LANGS:
    out_dir = os.path.join(ROOT, "jocs" if lang == "ca" else os.path.join(lang, "jocs"))
    os.makedirs(out_dir, exist_ok=True)
    for g in GAMES:
        with io.open(os.path.join(out_dir, g["slug"] + ".html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(fitxa_page(g, lang))
    with io.open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(hub_page(lang))
    print(f"ok {lang}: {len(GAMES)} fitxes + hub")
print(f"done: {len(LANGS) * (len(GAMES) + 1)} pages")
