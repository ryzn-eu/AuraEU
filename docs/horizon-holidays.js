(() => {
  if (document.getElementById("horizon-fest")) return;
  const base = document.currentScript.src;
  const messages = {
    it: [
      "Horizon augura un buon Natale a tutta la community!",
      "Horizon augura un felice anno nuovo a tutta la community!",
      "Chiudi",
    ],
    en: [
      "Horizon wishes the entire community a Merry Christmas!",
      "Horizon wishes the entire community a Happy New Year!",
      "Close",
    ],
    fr: [
      "Horizon souhaite un joyeux Noël à toute la communauté !",
      "Horizon souhaite une bonne année à toute la communauté !",
      "Fermer",
    ],
    es: [
      "¡Horizon desea una feliz Navidad a toda la comunidad!",
      "¡Horizon desea un feliz año nuevo a toda la comunidad!",
      "Cerrar",
    ],
    de: [
      "Horizon wünscht der gesamten Community frohe Weihnachten!",
      "Horizon wünscht der gesamten Community ein frohes neues Jahr!",
      "Schließen",
    ],
    pt: [
      "A Horizon deseja um feliz Natal a toda a comunidade!",
      "A Horizon deseja um feliz Ano Novo a toda a comunidade!",
      "Fechar",
    ],
    ro: [
      "Horizon urează întregii comunități un Crăciun fericit!",
      "Horizon urează întregii comunități un an nou fericit!",
      "Închide",
    ],
    ru: [
      "Horizon поздравляет всё сообщество с Рождеством!",
      "Horizon поздравляет всё сообщество с Новым годом!",
      "Закрыть",
    ],
    ar: [
      "تتمنى Horizon لجميع أفراد المجتمع عيد ميلاد مجيدًا!",
      "تتمنى Horizon لجميع أفراد المجتمع عامًا جديدًا سعيدًا!",
      "إغلاق",
    ],
    uk: [
      "Horizon вітає всю спільноту з Різдвом!",
      "Horizon вітає всю спільноту з Новим роком!",
      "Закрити",
    ],
    pl: [
      "Horizon życzy całej społeczności wesołych Świąt Bożego Narodzenia!",
      "Horizon życzy całej społeczności szczęśliwego Nowego Roku!",
      "Zamknij",
    ],
    zh: [
      "Horizon 祝所有社区成员圣诞快乐！",
      "Horizon 祝所有社区成员新年快乐！",
      "关闭",
    ],
    ja: [
      "Horizonより、コミュニティの皆さまにメリークリスマス！",
      "Horizonより、コミュニティの皆さまに新年のご挨拶を申し上げます！",
      "閉じる",
    ],
  };
  const host = document.createElement("horizon-season");
  host.id = "horizon-fest";
  const root = host.attachShadow({ mode: "open" });
  const css = document.createElement("link");
  css.rel = "stylesheet";
  css.href = new URL("horizon-holidays.css", base).href;
  const link = document.createElement("a");
  link.href = "https://wd-globalhorizon.com/santatracker/";
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  link.title = "Santa Tracker";
  link.setAttribute("aria-label", "Santa Tracker");
  link.innerHTML =
    '<span aria-hidden="true">🎅</span><strong>Santa Tracker</strong>';
  const note = document.createElement("aside"),
    text = document.createElement("span"),
    close = document.createElement("button");
  close.textContent = "×";
  note.append(text, close);
  const hide = document.createElement("button");
  hide.textContent = "×";
  hide.className = "hide";
  const dock = document.createElement("div");
  dock.append(link, hide);
  root.append(css, note, dock);
  document.body.append(host);
  let prev = "",
    dismissed = new Set();
  function refresh() {
    const d = new Date(),
      date = (d.getMonth() + 1) * 100 + d.getDate();
    const lang = navigator.language.toLowerCase().split("-")[0],
      m = messages[lang] || messages.en;
    const holiday = [1224, 1225].includes(date)
      ? 0
      : [1231, 101].includes(date)
        ? 1
        : -1;
    const key = d.getFullYear() + "-" + date + "-" + lang;
    if (prev === key) return;
    prev = key;
    note.dir = lang === "ar" ? "rtl" : "ltr";
    note.lang = messages[lang] ? lang : "en";
    note.hidden = holiday < 0 || dismissed.has(key);
    text.textContent = holiday < 0 ? "" : m[holiday];
    close.setAttribute("aria-label", m[2]);
    hide.setAttribute("aria-label", m[2] + " Santa Tracker");
    close.onclick = () => {
      note.hidden = true;
      dismissed.add(key);
    };
    hide.onclick = () => {
      dock.hidden = true;
    };
  }
  refresh();
  setInterval(refresh, 15000);
  document.addEventListener("visibilitychange", refresh);
  window.addEventListener("languagechange", refresh);
})();
