(() => {
  "use strict";
  const copy = {
    es: ["Ir al documento", "Conoce y explora", "Probar Operator", "Idioma de navegación", "Descargar el Markdown original", "En esta página", "Las explicaciones ayudan a leer; los documentos originales mantienen su autoridad y su estado. La interfaz no certifica traducción ni producción.", "Texto en su idioma fuente", "Traducción no disponible: se muestra el texto original", "Traducciones y paridad sujetas a su estado documentado"],
    en: ["Skip to the document", "Meet and explore", "Try Operator", "Navigation language", "Download the original Markdown", "On this page", "Explanations help readers; original documents retain their authority and status. The interface certifies neither translation nor production readiness.", "Text in its source language", "Translation unavailable: showing the original text", "Translations and parity retain their documented status"],
    de: ["Zum Dokument", "Kennenlernen und erkunden", "Operator testen", "Sprache der Navigation", "Original-Markdown herunterladen", "Auf dieser Seite", "Erläuterungen helfen beim Lesen; Originaldokumente behalten ihre Geltung und ihren Status. Die Oberfläche bestätigt weder Übersetzung noch Produktionsreife.", "Text in seiner Quellsprache", "Übersetzung fehlt: Originaltext wird angezeigt", "Übersetzungen und Gleichwertigkeit behalten ihren dokumentierten Status"],
    ca: ["Anar al document", "Coneix i explora", "Provar Operator", "Idioma de navegació", "Descarregar el Markdown original", "En aquesta pàgina", "Les explicacions ajuden a llegir; els originals conserven l'autoritat i l'estat. La interfície no certifica traducció ni producció.", "Text en l'idioma de la font", "Traducció no disponible: es mostra l'original", "Les traduccions i la paritat conserven el seu estat documentat"],
    fr: ["Aller au document", "Découvrir et explorer", "Essayer Operator", "Langue de navigation", "Télécharger le Markdown original", "Sur cette page", "Les explications facilitent la lecture ; les originaux conservent leur autorité et leur statut. L'interface ne certifie ni traduction ni mise en production.", "Texte dans sa langue source", "Traduction indisponible : affichage de l'original", "Les traductions et la parité conservent leur statut documenté"],
    ru: ["К документу", "Узнать и изучить", "Открыть Operator", "Язык навигации", "Скачать исходный Markdown", "На этой странице", "Пояснения помогают читать; исходные документы сохраняют силу и статус. Интерфейс не подтверждает перевод или готовность к эксплуатации.", "Текст на исходном языке", "Перевод недоступен: показан оригинал", "Переводы и эквивалентность сохраняют документированный статус"],
    he: ["מעבר למסמך", "היכרות ועיון", "פתיחת Operator", "שפת הניווט", "הורדת Markdown מקורי", "בדף זה", "ההסברים מסייעים לקריאה; מסמכי המקור שומרים על סמכותם ומצבם. הממשק אינו מאשר תרגום או מוכנות לייצור.", "הטקסט בשפת המקור", "אין תרגום זמין: מוצג המקור", "התרגומים וההתאמה שומרים על מעמדם המתועד"],
    "zh-Hans": ["跳至文档", "了解与探索", "试用 Operator", "导航语言", "下载原始 Markdown", "本页内容", "说明便于阅读；原始文档保留其效力和状态。界面不代表翻译认证或生产就绪。", "以原始语言显示文本", "暂无译文：显示原始文本", "翻译与一致性保留其记录状态"]
  };
  const keys = ["skip", "collection", "operator", "language", "download", "contents", "boundary"];
  const indexKeys = ["kicker", "title", "intro", "originTitle", "origin", "startTitle", "start", "try", "guide", "contributeTitle", "contribute", "contributeLink", "explore", "reviewed", "snapshot", "status", "language", "notice"];
  const cardIds = ["conoce", "operator-piloto", "capacidades", "contribuciones", "ecosistema", "catalogo", "autoridad", "charter", "kernel", "carta-nucleo", "simulation-charter"];
  const indexCopy = {
    "en": ["HUB_Optimus · Getting started", "From sources to a decision you can review", "HUB_Optimus is a platform created by Benjamin Gerrit Hoff to organize sources, distinguish claims from evidence, and prepare decisions people can review.", "How it began", "The public record starts in December 2025 with an exploration of peace, diplomacy, and stability. The question of how to reason from evidence and stay accountable grew into tools for working with sources and reviewing results.", "Your first step", "Paste a public or fictional text into Operator. Prepare a draft, check its claims against the text, and flag what you still don't know. Operator does not fetch URLs or verify facts. You make the decision.", "Try Operator", "Read the original guide (ES)", "How to contribute", "Start with a use case, a reproducible bug, or a small improvement. Find a related GitHub issue and explain what you would contribute and how to test it. Proposals are reviewed before changes are merged.", "Contribution guide (EN)", "Explore the project", "Collection review date:", "Source commit:", "This does not show the current status of services.", "Language", "The introduction is available in English. Linked documents retain their indicated original language."],
    "de": ["HUB_Optimus · Einstieg", "Von der Quelle zur nachvollziehbaren Entscheidung", "HUB_Optimus ist eine von Benjamin Gerrit Hoff entwickelte Plattform. Sie hilft dabei, Quellen zu ordnen, Aussagen von Belegen zu trennen und Entscheidungen so vorzubereiten, dass Menschen sie nachvollziehen und prüfen können.", "Wie alles begann", "Die öffentliche Projektgeschichte beginnt im Dezember 2025 mit Fragen zu Frieden, Diplomatie und Stabilität. Aus der Frage, wie man auf Grundlage von Belegen verantwortungsvoll urteilt, entstanden Werkzeuge für die Arbeit mit Quellen und die Prüfung von Ergebnissen.", "So fängst du an", "Füge einen öffentlichen oder erfundenen Text in Operator ein. Erstelle einen Entwurf, gleiche die Aussagen mit dem Text ab und markiere offene Fragen. Operator ruft keine URLs ab und prüft keine Tatsachen. Die Entscheidung bleibt bei dir.", "Operator ausprobieren", "Deutschen Einstieg lesen", "So kannst du mitarbeiten", "Beginne mit einem Anwendungsfall, einem nachvollziehbaren Fehler oder einem kleinen Verbesserungsvorschlag. Suche auf GitHub nach einem passenden Issue und beschreibe deinen Beitrag und wie man ihn prüfen kann. Änderungen werden vor der Übernahme geprüft.", "Leitfaden für Beiträge (EN)", "Das Projekt erkunden", "Stand der Dokumentensammlung:", "Quell-Commit:", "Daraus lässt sich der aktuelle Betriebsstatus nicht ableiten.", "Sprache", "Dieser Einstieg ist auf Deutsch. Bei verlinkten Dokumenten ist die jeweilige Originalsprache angegeben."],
    "ca": ["HUB_Optimus · Guia d'inici", "De les fonts a una decisió que es pot revisar", "HUB_Optimus és la plataforma que Benjamin Gerrit Hoff va crear per ordenar fonts, distingir les afirmacions de les proves i preparar decisions que les persones puguin revisar.", "Com va néixer", "La història pública comença el desembre de 2025 amb una exploració sobre pau, diplomàcia i estabilitat. La pregunta de com raonar amb proves i responsabilitat va donar lloc a eines per treballar amb fonts i revisar resultats.", "El primer pas", "Enganxa un text públic o inventat a Operator. Prepara un esborrany, contrasta les afirmacions amb el text i marca què et falta saber. Operator no consulta URL ni verifica els fets. La decisió és teva.", "Prova Operator", "Llegeix la guia original (ES)", "Com col·laborar", "Comença amb un cas d'ús, un error reproduïble o una millora petita. Cerca una incidència relacionada a GitHub i explica què hi aportaries i com comprovar-ho. Les propostes es revisen abans d'integrar canvis.", "Guia de contribució (EN)", "Explora el projecte", "Data de revisió de la col·lecció:", "Commit de les fonts:", "No indica l'estat actual dels serveis.", "Idioma", "La introducció és en català. Els documents enllaçats indiquen la llengua original."],
    "fr": ["HUB_Optimus · Premiers pas", "Des sources à une décision que l’on peut examiner", "HUB_Optimus est une plateforme créée par Benjamin Gerrit Hoff pour organiser les sources, distinguer les affirmations des éléments qui les étayent et préparer des décisions soumises à un examen humain.", "Les débuts du projet", "L’histoire publique commence en décembre 2025 par une réflexion sur la paix, la diplomatie et la stabilité. La question de savoir comment raisonner de façon responsable à partir de preuves a donné naissance à des outils pour travailler sur les sources et examiner les résultats.", "Par où commencer", "Collez un texte public ou fictif dans Operator. Préparez un brouillon, comparez les affirmations au texte et notez les questions en suspens. Operator ne consulte pas les URL et ne vérifie pas les faits. La décision vous revient.", "Essayer Operator", "Lire le guide original (ES)", "Comment contribuer", "Partez d’un cas d’usage, d’un bogue reproductible ou d’une petite amélioration. Cherchez un ticket pertinent sur GitHub et expliquez votre proposition et la façon de la vérifier. Les propositions sont examinées avant intégration.", "Guide de contribution (EN)", "Explorer le projet", "Date de révision de la collection :", "Commit des sources :", "Cela ne décrit pas l’état actuel des services.", "Langue", "L’introduction est en français. La langue originale des documents est indiquée."],
    "ru": ["HUB_Optimus · Первые шаги", "От источников к решению, которое можно проверить", "HUB_Optimus — платформа, созданная Беньямином Герритом Хоффом для работы с источниками. Она помогает отличать утверждения от подтверждающих материалов и готовить решения, которые могут проверить люди.", "Как всё началось", "Публичная история проекта началась в декабре 2025 года с изучения вопросов мира, дипломатии и стабильности. Из вопроса о том, как ответственно делать выводы на основе доказательств, выросли инструменты для работы с источниками и проверки результатов.", "С чего начать", "Вставьте общедоступный или вымышленный текст в Operator. Подготовьте черновик, сверьте утверждения с текстом и отметьте открытые вопросы. Operator не открывает ссылки и не проверяет факты. Решение остаётся за вами.", "Попробовать Operator", "Читать оригинал руководства (ES)", "Как помочь проекту", "Начните со сценария использования, воспроизводимой ошибки или небольшого улучшения. Найдите подходящую задачу на GitHub и объясните, что предлагаете и как это проверить. Предложения рассматривают до включения изменений.", "Руководство для участников (EN)", "Изучить проект", "Дата проверки подборки:", "Коммит источников:", "Не отражает текущее состояние сервисов.", "Язык", "Введение доступно на русском. Для документов по ссылкам указан язык оригинала."],
    "he": ["HUB_Optimus · צעדים ראשונים", "ממקורות להחלטה שאפשר לבחון", "HUB_Optimus היא פלטפורמה שבנימין חריט הוף יצר כדי לארגן מקורות, להפריד בין טענות לראיות ולהכין החלטות שבני אדם יכולים לבחון.", "איך זה התחיל", "התיעוד הפומבי מתחיל בדצמבר 2025, בבחינה של שאלות על שלום, דיפלומטיה ויציבות. מתוך השאלה כיצד להסיק מסקנות באחריות ועל בסיס ראיות, צמחו כלים לעבודה עם מקורות ולבדיקת תוצאות.", "הצעד הראשון שלך", "הדביקו טקסט פומבי או בדוי ב־Operator. הכינו טיוטה, השוו את הטענות לטקסט וסמנו שאלות פתוחות. Operator לא פותח כתובות אינטרנט ולא מאמת עובדות. ההחלטה נשארת בידיכם.", "לנסות את Operator", "לקרוא את המדריך המקורי (ES)", "איך משתתפים", "התחילו בתרחיש שימוש, בתקלה שאפשר לשחזר או בשיפור קטן. חפשו משימה קשורה ב־GitHub והסבירו מה אתם מציעים ואיך אפשר לבדוק זאת. ההצעות נבדקות לפני שילוב השינויים.", "מדריך לתרומה (EN)", "להכיר את הפרויקט", "תאריך סקירת האוסף:", "גרסת המקורות:", "מידע זה אינו מעיד על מצב השירותים כיום.", "שפה", "המבוא בעברית. ליד המסמכים המקושרים מצוינת שפת המקור."],
    "zh-Hans": ["HUB_Optimus · 入门指南", "从资料来源到可复核的决策", "HUB_Optimus 是由本雅明·格里特·霍夫创建的平台，旨在整理资料来源、区分主张与证据，并帮助人们准备和复核决策。", "项目的起源", "项目的公开记录始于 2025 年 12 月，最初探索和平、外交与稳定。如何依据证据作出负责任的判断？这个问题逐步催生了整理来源和复核结果的工具。", "迈出第一步", "将一段公开或虚构的文本粘贴到 Operator 中。生成草稿，对照原文核对各项主张，并标记未解决的问题。Operator 不访问网址，也不核实事实。决定仍由你作出。", "试用 Operator", "阅读原版指南（西班牙语）", "如何参与", "从一个使用场景、可复现的问题或小改进开始。在 GitHub 上寻找相关议题，说明你想贡献什么，以及如何验证。建议经审查后才会合入。", "贡献指南（英语）", "探索项目", "文档集审查日期：", "来源提交：", "此处不反映服务当前的运行状态。", "语言", "本导读为简体中文，链接旁标明文档的原始语言。"]
  };
  const indexCards = {
    "en": [["Meet HUB_Optimus", "A plain-language introduction, example, and history."], ["A first case with Operator", "Steps to prepare, review, copy, and clear a fictional draft. Visual acceptance is pending."], ["Capabilities and pilots", "What each component can do and what remains to be validated."], ["History and contributions", "A sourced record of milestones, work, and credit."], ["Ecosystem work", "Creation, integration, submission, and provider acceptance are distinct."], ["Component catalogue", "Technical components, their status, and their limits."], ["Founder, ownership, and human authority", "The complete original and the status of each rendering."], ["Governance charter", "Principles and limits; includes the full preamble."], ["Kernel principles", "Principles of assessment and review, not an automatic executor."], ["Simulation core charter (ES)", "Principles and constraints; not evidence of full implementation."], ["Simulation core charter (EN)", "The English source does not establish reviewed parity."]],
    "de": [["HUB_Optimus kennenlernen", "Eine verständliche Einführung mit Beispiel und Projektgeschichte."], ["Ein erster Fall mit Operator", "Einen fiktiven Entwurf erstellen, prüfen, kopieren und löschen. Die visuelle Abnahme steht noch aus."], ["Funktionen und Pilotprojekte", "Was die einzelnen Komponenten leisten und was noch geprüft werden muss."], ["Geschichte und Beiträge", "Meilensteine, Beiträge und Mitwirkende mit Quellenangaben."], ["Arbeit im Ökosystem", "Eigenentwicklungen, Integrationen, Einreichungen und Annahmen durch Anbieter sind verschiedene Dinge."], ["Komponentenkatalog", "Technische Komponenten mit ihrem jeweiligen Stand und ihren Grenzen."], ["Gründer, Eigentum und menschliche Entscheidungsbefugnis", "Das vollständige Original mit dem Status der jeweiligen Fassungen."], ["Governance-Charta", "Grundsätze und Grenzen, einschließlich der vollständigen Präambel."], ["Grundsätze des Kernels", "Regeln für Bewertung und Prüfung, kein automatisches Ausführungssystem."], ["Charta des Simulationskerns (ES)", "Grundsätze und Grenzen, kein Nachweis einer vollständigen Umsetzung."], ["Charta des Simulationskerns (EN)", "Die englische Fassung belegt keine geprüfte Gleichwertigkeit."]],
    "ca": [["Coneix HUB_Optimus", "Una introducció clara, un exemple i la història."], ["Un primer cas amb Operator", "Prepara, revisa, copia i suprimeix un esborrany fictici. L'acceptació visual és pendent."], ["Capacitats i pilots", "Què fa cada component i què queda per validar."], ["Història i contribucions", "Fites i contribucions amb fonts i crèdits."], ["Treball a l'ecosistema", "Crear, integrar, presentar i obtenir l'acceptació d'un proveïdor són passos diferents."], ["Catàleg de components", "Components tècnics, estat i límits."], ["Fundador, propietat i autoritat humana", "Original complet i estat de cada versió."], ["Carta de govern", "Principis i límits, amb el preàmbul complet."], ["Principis del nucli", "Principis d'avaluació i revisió, no un executor automàtic."], ["Carta del nucli de simulació (ES)", "Principis i restriccions, sense acreditar una implementació completa."], ["Carta del nucli de simulació (EN)", "La versió anglesa no acredita una equivalència revisada."]],
    "fr": [["Découvrir HUB_Optimus", "Une introduction simple, un exemple et l’histoire du projet."], ["Un premier cas avec Operator", "Préparer, réviser, copier et effacer un brouillon fictif. La validation visuelle reste à faire."], ["Capacités et pilotes", "Ce que fait chaque composant et ce qui reste à valider."], ["Historique et contributions", "Étapes, contributions et crédits avec leurs sources."], ["Travaux dans l’écosystème", "Créer, intégrer, soumettre et être accepté par un fournisseur sont des étapes distinctes."], ["Catalogue des composants", "Les composants techniques, leur état et leurs limites."], ["Fondateur, propriété et autorité humaine", "Le texte original complet et le statut des différentes versions."], ["Charte de gouvernance", "Principes, limites et préambule complet."], ["Principes du noyau", "Des règles d’évaluation et de révision, pas un système d’exécution automatique."], ["Charte du noyau de simulation (ES)", "Principes et contraintes, sans preuve de mise en œuvre complète."], ["Charte du noyau de simulation (EN)", "La version anglaise ne prouve pas une équivalence vérifiée."]],
    "ru": [["Что такое HUB_Optimus", "Понятное введение, пример и история проекта."], ["Первый пример в Operator", "Как создать, проверить, скопировать и удалить вымышленный черновик. Визуальная приёмка ещё не завершена."], ["Возможности и пилотные проекты", "Что умеют компоненты и что ещё предстоит проверить."], ["История и вклад участников", "Этапы, работы и авторы со ссылками на источники."], ["Работа в экосистеме", "Разработка, интеграция, подача и принятие поставщиком — разные этапы."], ["Каталог компонентов", "Технические компоненты, их состояние и ограничения."], ["Основатель, собственность и человеческая ответственность", "Полный оригинал и сведения о статусе каждой версии."], ["Хартия управления", "Принципы, ограничения и полный текст преамбулы."], ["Принципы ядра", "Правила оценки и проверки, а не автоматическое исполнение."], ["Хартия ядра симуляции (ES)", "Принципы и ограничения не подтверждают полную реализацию."], ["Хартия ядра симуляции (EN)", "Английская версия не подтверждает проверенную эквивалентность."]],
    "he": [["להכיר את HUB_Optimus", "היכרות בשפה פשוטה, דוגמה והיסטוריה."], ["מקרה ראשון עם Operator", "הכנה, בדיקה, העתקה ומחיקה של טיוטה בדויה. הבדיקה החזותית טרם הושלמה."], ["יכולות ופיילוטים", "מה כל רכיב עושה ומה נותר לבדוק."], ["היסטוריה ותרומות", "אבני דרך ותרומות עם מקורות וייחוס."], ["עבודה במערכת הרחבה", "פיתוח, שילוב, הגשה וקבלה בידי ספק הם שלבים שונים."], ["קטלוג רכיבים", "רכיבים טכניים, מצבם ומגבלותיהם."], ["מייסד, בעלות וסמכות אנושית", "המקור המלא ומעמדה של כל גרסה."], ["אמנת ממשל", "עקרונות, מגבלות ומבוא מלא."], ["עקרונות הליבה", "כללי הערכה וביקורת, לא מנגנון ביצוע אוטומטי."], ["אמנת ליבת הסימולציה (ES)", "עקרונות ומגבלות, ללא הוכחה ליישום מלא."], ["אמנת ליבת הסימולציה (EN)", "הגרסה האנגלית אינה מעידה על שקילות שנבדקה."]],
    "zh-Hans": [["了解 HUB_Optimus", "用通俗的语言介绍项目、示例和来历。"], ["Operator 的第一个案例", "准备、复核、复制并清除一份虚构草稿。视觉验收尚未完成。"], ["功能与试点", "各组件能做什么，以及哪些功能仍有待验证。"], ["项目历史与贡献", "带有出处和贡献者署名的记录。"], ["生态合作与开发", "自主开发、集成、提交和供应商接受是不同阶段。"], ["组件目录", "技术组件、当前状态及适用范围。"], ["创始人、所有权与人类决策权", "完整原文以及各语言版本的状态。"], ["治理章程", "原则、限制及完整序言。"], ["核心原则", "用于评估和复核的原则，不是自动执行器。"], ["模拟核心章程（西班牙语）", "原则与限制不等于已完整实现。"], ["模拟核心章程（英语）", "英文版不代表对应内容的等效性已经过审核。"]]
  };
  let requested = document.documentElement.lang === "de" ? "de" : "es";
  try {
    const value = new URLSearchParams(window.location.search).get("lang");
    if (Object.prototype.hasOwnProperty.call(copy, value)) requested = value;
  } catch { /* The source and all links remain readable without the enhancement. */ }
  const isGuide = document.body.getAttribute("data-source-id") === "conoce";
  if (isGuide && requested === "de" && document.documentElement.lang !== "de") {
    const link = document.querySelector('[data-reader-language="de"][hreflang="de"]');
    if (link) {
      window.location.replace(new URL(link.getAttribute("href"), window.location.href).href);
      return;
    }
  }
  const dictionary = copy[requested];
  document.querySelectorAll("[data-reader-copy]").forEach((node) => {
    const index = keys.indexOf(node.getAttribute("data-reader-copy"));
    if (index < 0) return;
    node.textContent = dictionary[index];
    node.lang = requested;
    node.dir = requested === "he" ? "rtl" : "ltr";
  });
  document.querySelectorAll("[data-reader-controls]").forEach((node) => {
    node.lang = requested;
    node.dir = requested === "he" ? "rtl" : "ltr";
  });
  document.querySelectorAll("[data-reader-language]").forEach((node) => {
    if (node.getAttribute("data-reader-language") === requested) node.setAttribute("aria-current", "true");
  });
  document.querySelectorAll("[data-reader-home], [data-reader-operator], [data-reader-document]").forEach((node) => {
    const url = new URL(node.getAttribute("href"), window.location.href);
    if (requested === "de" && node.hasAttribute("data-reader-document") &&
        url.origin === window.location.origin && url.pathname.endsWith("/conoce/index.html")) {
      url.pathname = url.pathname.replace(/index[.]html$/, "index.de.html");
      node.setAttribute("hreflang", "de");
    }
    url.searchParams.set("lang", requested);
    node.setAttribute("href", url.href);
  });
  if (document.querySelector("[data-reader-index]")) {
    const direction = requested === "he" ? "rtl" : "ltr";
    const editorial = indexCopy[requested];
    document.documentElement.lang = requested;
    document.documentElement.dir = direction;
    const title = document.querySelector("title");
    if (title) {
      title.lang = requested;
      title.textContent = `${dictionary[1]} · HUB_Optimus`;
    }
    const languageLabel = editorial ? editorial[indexKeys.indexOf("language")] : "Idioma";
    const languageText = document.querySelector('[data-reader-copy="language"]');
    if (languageText) languageText.textContent = languageLabel;
    const languageNav = document.querySelector(".reader-language nav");
    if (languageNav) languageNav.setAttribute("aria-label", languageLabel);
    const topNav = document.querySelector(".reader-header nav");
    if (topNav) topNav.setAttribute("aria-label", dictionary[1]);

    if (editorial) {
      document.querySelectorAll("[data-index-copy]").forEach((node) => {
        const index = indexKeys.indexOf(node.getAttribute("data-index-copy"));
        if (index >= 0) node.textContent = editorial[index];
      });
      const cards = indexCards[requested];
      for (const [attribute, column] of [["data-index-title", 0], ["data-index-summary", 1]]) {
        document.querySelectorAll(`[${attribute}]`).forEach((node) => {
          const index = cardIds.indexOf(node.getAttribute(attribute));
          if (index < 0) return;
          node.textContent = cards[index][column];
          node.lang = requested;
        });
      }
      const sourceLabels = {en: "Original", de: "Original", ca: "Original", fr: "Original",
        ru: "Оригинал", he: "מקור", "zh-Hans": "原文"};
      document.querySelectorAll("[data-index-source]").forEach((node) => {
        const language = node.getAttribute("data-index-source");
        node.textContent = `${sourceLabels[requested]}: ${language.toUpperCase()}`;
      });
    }
    if (requested === "de") {
      const guide = document.querySelector('[data-index-copy="guide"]');
      if (guide) guide.setAttribute("hreflang", "de");
    }
    const notice = document.getElementById("reader-language-notice");
    if (notice) {
      notice.lang = requested;
      notice.dir = direction;
      notice.textContent = editorial ? editorial[indexKeys.indexOf("notice")] :
        "La introducción está en español. Los documentos enlazados indican el idioma original.";
    }
    return;
  }
  const source = document.body.getAttribute("data-source-language");
  const multi = document.body.getAttribute("data-source-languages");
  const notice = document.getElementById("reader-language-notice");
  if (notice) {
    notice.lang = requested;
    notice.dir = requested === "he" ? "rtl" : "ltr";
    if (isGuide && source === "de" && requested === "de") return;
    notice.textContent = `${requested === source ? dictionary[7] : dictionary[8]} (${multi || source}). ${dictionary[9]}.`;
  }
  // Content lang/dir and normative text remain those of the original source.
})();
