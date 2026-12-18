const byId = id => document.getElementById(id);
const project = JSON.parse(byId("wireframe-project").textContent);
const saved = JSON.parse(byId("wireframe-state").textContent);
const availableRoles = saved.roleFilter ? [saved.roleFilter] : project.roles ?? [];
const defaultRole = availableRoles.includes("user") ? "user" : availableRoles[0] ?? "default";
const state = {
  roleFilter: saved.roleFilter ?? null,
  role: availableRoles.includes(saved.role) ? saved.role : defaultRole,
  screen: saved.screen,
  menuOpen: saved.menuOpen ?? !matchMedia("(max-width: 900px)").matches,
  reviewOpen: saved.reviewOpen ?? true,
  comments: saved.comments ?? {},
  forms: saved.forms ?? {},
  tables: saved.tables ?? {}
};
const main = byId("main-content");
const nav = byId("navigation");
const viewDialog = byId("view-dialog");
const saveDialog = byId("save-dialog");
let activeModal = null;
let dialogInvoker = null;
let statusTimer;

function allowed(roles) {
  return !roles?.length || roles.includes(state.role);
}

function visibleScreens() {
  return project.screens.filter(screen => allowed(screen.roles));
}

function currentScreen() {
  return visibleScreens().find(screen => screen.id === state.screen) ?? visibleScreens()[0];
}

function dataKey(block) {
  return currentScreen().id + ":" + block.id;
}

function commentKey(modal) {
  return [currentScreen().id, state.role, modal?.id ?? "", modal ? "modal" : "main"].join(":");
}

function attachComment(input, modal) {
  const key = commentKey(modal);
  input.value = state.comments[key] ?? "";
  input.oninput = () => { state.comments[key] = input.value; };
}

function notify(message) {
  const status = byId("status");
  status.textContent = message;
  status.hidden = false;
  clearTimeout(statusTimer);
  statusTimer = setTimeout(() => { status.hidden = true; }, 4000);
}

function syncMenu() {
  byId("workspace").classList.toggle("menu-open", project.layout !== "top-tabs" && state.menuOpen);
  byId("menu-toggle").setAttribute("aria-expanded", String(state.menuOpen));
}

function syncReview() {
  const control = byId("review-toggle");
  byId("workspace").classList.toggle("review-closed", !state.reviewOpen);
  byId("review").hidden = !state.reviewOpen;
  control.setAttribute("aria-expanded", String(state.reviewOpen));
  control.textContent = state.reviewOpen ? "기획서 패널 접기" : "기획서 패널 열기";
}

const groupVisibility = new Map();
function renderNavigation() {
  nav.replaceChildren();
  const groups = new Map();
  for (const screen of visibleScreens()) {
    let parent = nav;
    if (screen.group && project.layout !== "top-tabs") {
      if (!groups.has(screen.group)) {
        const group = element("details");
        group.open = groupVisibility.get(screen.group) ?? true;
        if (screen.group === currentScreen().group) group.open = true;
        group.addEventListener("toggle", () => { groupVisibility.set(screen.group, group.open); });
        group.append(element("summary", screen.group));
        nav.append(group);
        groups.set(screen.group, group);
      }
      parent = groups.get(screen.group);
    }
    const entry = button(screen.title, () => goTo(screen.id));
    if (screen.id === state.screen) entry.setAttribute("aria-current", "page");
    parent.append(entry);
  }
}

function renderRoles() {
  const container = byId("role-switch");
  container.hidden = availableRoles.length < 2;
  container.replaceChildren();
  if (container.hidden) return;
  for (const role of availableRoles) {
    const option = button(role === "admin" ? "관리자 화면" : "사용자 화면", () => {
      state.role = role;
      render();
      container.querySelector('[aria-pressed="true"]').focus();
    });
    option.setAttribute("aria-pressed", String(role === state.role));
    container.append(option);
  }
}

function goTo(id) {
  if (!visibleScreens().some(screen => screen.id === id)) return;
  if (viewDialog.open) viewDialog.close();
  state.screen = id;
  if (matchMedia("(max-width: 900px)").matches) state.menuOpen = false;
  render();
  main.focus();
}

function renderView(view, container, descriptions) {
  const blocks = view.blocks.filter(block => allowed(block.roles));
  const sections = new Map();
  container.replaceChildren();
  descriptions.replaceChildren();
  for (const block of blocks) {
    const section = element("section", undefined, "block");
    section.dataset.block = block.id;
    if (block.title) section.append(element("h3", block.title));
    blockRenderers[block.type](block, section);
    container.append(section);
    sections.set(block.id, section);
  }
  let ordinal = 0;
  for (const row of view.description ?? []) {
    if (!allowed(row.roles) || (row.target && !sections.has(row.target))) continue;
    const target = sections.get(row.target);
    const number = target ? String(++ordinal) : "–";
    const entry = element("tr");
    entry.append(element("td", number, "ordinal"), element("td", row.text));
    descriptions.append(entry);
    if (!target) continue;
    let markers = target.querySelector(".markers");
    if (!markers) {
      markers = element("div", undefined, "markers");
      target.prepend(markers);
    }
    markers.append(element("span", number, "marker"));
    entry.tabIndex = 0;
    entry.addEventListener("mouseenter", () => target.classList.add("highlighted"));
    entry.addEventListener("mouseleave", () => target.classList.remove("highlighted"));
    entry.addEventListener("focus", () => target.classList.add("highlighted"));
    entry.addEventListener("blur", () => target.classList.remove("highlighted"));
  }
  if (!descriptions.childElementCount) {
    const entry = element("tr");
    entry.append(element("td", "–", "ordinal"), element("td", "등록된 설명이 없습니다."));
    descriptions.append(entry);
  }
}

function openModal(id) {
  const view = currentScreen().modals?.find(item => item.id === id && allowed(item.roles));
  if (!view) return;
  if (!viewDialog.open) dialogInvoker = document.activeElement;
  activeModal = view;
  byId("dialog-title").textContent = view.title;
  const review = byId("dialog-review");
  const table = byId("description-list").closest("table").cloneNode(false);
  const head = byId("description-list").previousElementSibling.cloneNode(true);
  const descriptions = element("tbody");
  table.append(head, descriptions);
  const comment = element("textarea");
  comment.id = "modal-comment";
  comment.rows = 4;
  comment.placeholder = "이 모달에 대한 검토 의견을 입력하세요.";
  const label = element("label", "Comment", "field");
  label.htmlFor = comment.id;
  const commentPanel = element("div", undefined, "comment-panel");
  commentPanel.append(label, comment);
  const specPanel = element("section", undefined, "spec-panel");
  specPanel.append(table);
  review.replaceChildren(specPanel, commentPanel);
  renderView(view, byId("dialog-content"), descriptions);
  attachComment(comment, view);
  if (!viewDialog.open) viewDialog.showModal();
  byId("close-dialog").focus();
}

function render() {
  const screen = currentScreen();
  state.screen = screen.id;
  syncMenu();
  syncReview();
  renderRoles();
  renderNavigation();
  renderView(screen, main, byId("description-list"));
  main.prepend(element("h2", screen.title));
  if (project.notes?.length) {
    const notes = element("details", undefined, "project-notes");
    notes.append(element("summary", "기획 확인 사항"));
    const list = element("ul");
    for (const note of project.notes) list.append(element("li", note));
    notes.append(list);
    main.append(notes);
  }
  attachComment(byId("comment"), null);
}

// Capture the HTML shell before rendering. Each export replaces only the
// dedicated JSON node in a detached copy and takes one browser serialization.
function setup() {
  const shell = document.documentElement.cloneNode(true);
  const saveButton = byId("save-as");
  const filename = byId("filename");
  byId("workspace").classList.toggle("tabs", project.layout === "top-tabs");
  byId("menu-toggle").hidden = project.layout === "top-tabs";
  byId("menu-toggle").addEventListener("click", () => {
    state.menuOpen = !state.menuOpen;
    syncMenu();
  });
  byId("review-toggle").addEventListener("click", () => {
    state.reviewOpen = !state.reviewOpen;
    syncReview();
  });
  byId("close-dialog").addEventListener("click", () => viewDialog.close());
  viewDialog.addEventListener("close", () => {
    if (viewDialog.open) return;
    activeModal = null;
    if (dialogInvoker?.isConnected) dialogInvoker.focus();
    dialogInvoker = null;
  });
  saveButton.addEventListener("click", () => {
    filename.value = (project.title + "-검토본").replace(/[<>:"/\\|?*\x00-\x1f]/g, "-").slice(0, 160) + ".html";
    saveDialog.showModal();
    filename.select();
  });
  byId("cancel-save").addEventListener("click", () => saveDialog.close());
  byId("save-form").addEventListener("submit", event => {
    event.preventDefault();
    const name = filename.value.trim().replace(/[<>:"/\\|?*\x00-\x1f]/g, "-").replace(/[. ]+$/, "");
    if (!name) {
      filename.value = "";
      filename.reportValidity();
      return;
    }
    const output = shell.cloneNode(true);
    output.querySelector("#wireframe-state").textContent = JSON.stringify(state).replace(/</g, "\\u003c");
    const file = new Blob(["<!doctype html>\n", output.outerHTML], { type: "text/html;charset=utf-8" });
    const link = element("a");
    link.href = URL.createObjectURL(file);
    link.download = /\.html?$/i.test(name) ? name : name + ".html";
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 3000);
    saveDialog.close();
    notify("현재 상태를 포함한 HTML 다운로드를 시작했습니다.");
  });
  render();
}

document.addEventListener("DOMContentLoaded", setup, { once: true });
