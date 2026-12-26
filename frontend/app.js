// Shell behaviour. Pages work without it wherever a plain link or form can do the job.
(() => {
  const $ = (selector, root = document) => root.querySelector(selector);
  const drawer = $("#drawer");
  const palette = $("#palette");
  const navSheet = $("#nav-sheet");
  const root = document.documentElement;

  const remember = (name, value) => {
    document.cookie = `${name}=${value};path=/;max-age=31536000;samesite=lax${location.protocol === "https:" ? ";secure" : ""}`;
  };

  const toast = (text, kind = "info") => {
    const region = $("#toasts");
    const template = $("#toast-template");
    if (!region || !template) return;
    const node = template.content.firstElementChild.cloneNode(true);
    node.dataset.kind = kind;
    $("[data-text]", node).textContent = text;
    region.append(node);
    if (kind !== "error") setTimeout(() => node.remove(), 6000);
  };
  document.addEventListener("toast", (event) => toast(event.detail.text, event.detail.kind));

  const openPalette = () => {
    if (!palette || palette.open) return;
    palette.showModal();
    const input = $("input", palette);
    input.select();
    htmx.trigger(input, "palette-open");
  };

  document.addEventListener("click", (event) => {
    const target = event.target.closest("[data-do]");
    if (event.target instanceof HTMLDialogElement) event.target.close();
    for (const menu of document.querySelectorAll("details.menu[open]")) {
      if (!menu.contains(event.target)) menu.open = false;
    }
    if (!target) return;
    const action = target.dataset.do;
    if (action === "close") target.closest("dialog").close();
    if (action === "dismiss") target.closest("[data-dismissable]").remove();
    if (action === "palette") openPalette();
    if (action === "nav-sheet") {
      navSheet.showModal();
      const group = target.dataset.group && $(`details[data-group="${target.dataset.group}"]`, navSheet);
      if (group) {
        group.open = true;
        $("summary", group).focus();
      }
    }
    if (action === "nav-toggle") {
      const shell = $(".shell");
      const collapsed = shell.dataset.nav !== "collapsed";
      shell.dataset.nav = collapsed ? "collapsed" : "full";
      remember("pnm_nav", shell.dataset.nav);
      $(collapsed ? ".rail-mini [data-do=nav-toggle]" : ".rail [data-do=nav-toggle]").focus();
    }
  });

  document.addEventListener("keydown", (event) => {
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      openPalette();
    }
    if (event.key === "Escape") {
      const menu = event.target.closest?.("details.menu[open]");
      if (menu) {
        menu.open = false;
        $("summary", menu).focus();
      }
    }
    // Enter in the command box opens the first result.
    if (event.key === "Enter" && event.target.matches?.("#palette input")) {
      event.preventDefault();
      $("#palette-results [data-stop]")?.click();
    }
    // Arrow keys move through any vertical list of results or grid rows.
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      const list = event.target.closest?.("[data-arrows]");
      if (!list || event.target.matches("select, textarea, [type=radio]")) return;
      const stops = [...list.querySelectorAll("[data-stop]")];
      if (!stops.length) return;
      event.preventDefault();
      const next = stops.indexOf(event.target) + (event.key === "ArrowDown" ? 1 : -1);
      if (next < 0) (list.querySelector("input") ?? stops[0]).focus();
      else stops[Math.min(next, stops.length - 1)].focus();
    }
  });

  document.addEventListener("change", (event) => {
    if (event.target.name === "pnm-scheme") {
      root.dataset.scheme = event.target.value;
      remember("pnm_scheme", event.target.value);
    }
    if (event.target.matches("[data-autosubmit]")) event.target.form.requestSubmit();
  });

  // Keep the colour picker and its text field in step.
  document.addEventListener("input", (event) => {
    const pair = event.target.closest?.("[data-color-pair]");
    if (!pair) return;
    const [picker, text] = pair.querySelectorAll("input");
    if (event.target === picker) {
      text.value = picker.value.toUpperCase();
      text.dispatchEvent(new Event("change", { bubbles: true }));
    } else if (/^#[0-9a-f]{6}$/i.test(text.value)) {
      picker.value = text.value;
    }
  });

  // Draft themes are previewed on a sample only. Nothing changes for anyone until publishing.
  const paintSample = () => {
    for (const sample of document.querySelectorAll("[data-tokens]")) {
      const tokens = JSON.parse(sample.dataset.tokens);
      for (const [name, value] of Object.entries(tokens)) sample.style.setProperty(name, value);
    }
  };

  document.addEventListener("htmx:afterSwap", (event) => {
    paintSample();
    if (event.detail.target.id === "drawer-content" && !drawer.open) {
      if (palette?.open) palette.close();
      if (navSheet?.open) navSheet.close();
      drawer.showModal();
    }
  });
  document.addEventListener("htmx:sendError", () => toast(document.body.dataset.offline, "error"));
  document.addEventListener("htmx:responseError", (event) => {
    if (!event.detail.xhr.getResponseHeader("HX-Trigger")) toast(document.body.dataset.failed, "error");
  });

  const connection = () => {
    const banner = $("#offline-banner");
    if (banner) banner.hidden = navigator.onLine;
  };
  addEventListener("online", connection);
  addEventListener("offline", connection);
  connection();
  paintSample();

  for (const node of document.querySelectorAll("#messages > li")) toast(node.textContent.trim(), node.dataset.kind);
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js");
})();
