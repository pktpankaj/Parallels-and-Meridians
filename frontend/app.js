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

  const clearDialogAlerts = () => {
    for (const region of document.querySelectorAll(".dialog-alert")) region.textContent = "";
  };

  const toast = (text, kind = "info") => {
    // Content behind a modal dialog is neither visible nor announced, so errors go inside it.
    const alert = kind === "error" && $("dialog[open] .dialog-alert");
    if (alert) {
      alert.textContent = text;
      alert.scrollIntoView({ block: "nearest" });
      return;
    }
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

  // Closing a dialog returns focus to what opened it. Some browsers do not focus a clicked
  // button, so the opener is remembered as well.
  let opener = null;
  drawer?.addEventListener("close", () => {
    clearDialogAlerts();
    if (document.activeElement === document.body && opener?.isConnected) opener.focus();
  });

  document.addEventListener("htmx:afterSwap", (event) => {
    paintSample();
    const { target, requestConfig } = event.detail;
    if (target.id === "contrast") {
      const accent = $("#accent");
      if ($("#accent-error")) accent.setAttribute("aria-invalid", "true");
      else accent.removeAttribute("aria-invalid");
    }
    if (target.id !== "drawer-content") return;
    if (!drawer.open) {
      if (palette?.open) palette.close();
      if (navSheet?.open) navSheet.close();
      opener = requestConfig.elt;
      drawer.showModal();
    }
    // Each step replaces the control that had focus. Start at the problem, or at the heading.
    ($("[aria-invalid=true]", drawer) ?? $("#drawer-title", drawer))?.focus();
  });
  document.addEventListener("htmx:beforeRequest", clearDialogAlerts);
  // Column headers sort the grid too, so the filter form follows the address.
  document.addEventListener("htmx:pushedIntoHistory", () => {
    const params = new URLSearchParams(location.search);
    for (const control of document.querySelectorAll("[data-from-url]")) {
      if (params.has(control.name)) control.value = params.get(control.name);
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
