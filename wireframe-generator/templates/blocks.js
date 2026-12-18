function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function button(label, action, className) {
  const control = element("button", label, className);
  control.type = "button";
  control.addEventListener("click", action);
  return control;
}

function renderText(block, section) {
  section.append(element("p", block.text, "preline"));
}

function renderItems(block, section) {
  const layout = block.type === "metrics" ? "metrics" : "";
  const list = element(block.type === "detail" ? "dl" : "ul", undefined, layout);
  for (const item of block.items) {
    if (block.type === "detail") {
      list.append(element("dt", item.label), element("dd", item.value ?? ""));
    } else if (block.type === "metrics") {
      const entry = element("li", undefined, "metric");
      entry.append(element("span", item.label), element("strong", item.value ?? ""));
      list.append(entry);
    } else {
      const entry = element("li");
      entry.append(element("strong", item.label));
      if (item.value) entry.append(document.createTextNode(" " + item.value));
      list.append(entry);
    }
  }
  section.append(list);
}

function renderTree(block, section) {
  function branch(items) {
    const list = element("ul");
    for (const item of items) {
      const entry = element("li", item.value ? item.label + " · " + item.value : item.label);
      if (item.children?.length) entry.append(branch(item.children));
      list.append(entry);
    }
    return list;
  }
  section.append(branch(block.items));
}

function renderTable(block, section) {
  const key = dataKey(block);
  const canEdit = block.editable && allowed(block.editableRoles);
  const rows = Object.hasOwn(state.tables, key)
    ? state.tables[key] : block.rows.map(row => ({ ...row }));
  const body = element("tbody");
  let query = "";

  function rememberRows() {
    state.tables[key] = rows;
  }

  function draw() {
    body.replaceChildren();
    rows.forEach((row, index) => {
      if (!block.columns.some(column => (row[column.id] ?? "").toLowerCase().includes(query))) return;
      const tr = element("tr");
      for (const column of block.columns) {
        const td = element("td");
        const value = row[column.id] ?? "";
        if (canEdit) {
          const input = element("input");
          input.setAttribute("aria-label", `${index + 1}행 ${column.label}`);
          input.value = value;
          input.addEventListener("input", () => {
            row[column.id] = input.value;
            rememberRows();
          });
          td.append(input);
        } else {
          td.textContent = value;
        }
        tr.append(td);
      }
      if (canEdit) {
        const td = element("td");
        const remove = button("삭제", () => {
          rows.splice(index, 1);
          rememberRows();
          draw();
          addButton.focus();
        });
        remove.setAttribute("aria-label", `${index + 1}행 삭제`);
        td.append(remove);
        tr.append(td);
      }
      body.append(tr);
    });
    if (!body.childElementCount) {
      const tr = element("tr");
      const td = element("td", query ? "검색 결과가 없습니다." : "표에 표시할 항목이 없습니다.");
      td.colSpan = block.columns.length + Number(canEdit);
      tr.append(td);
      body.append(tr);
    }
  }

  const controls = element("div", undefined, "button-row");
  const search = element("input");
  if (block.searchable) {
    search.type = "search";
    search.placeholder = "표 검색";
    search.setAttribute("aria-label", (block.title || "표") + " 검색");
    search.addEventListener("input", () => {
      query = search.value.trim().toLowerCase();
      draw();
    });
    controls.append(search);
  }
  const addButton = button("행 추가", () => {
    rows.push({});
    rememberRows();
    query = "";
    search.value = "";
    draw();
    body.lastElementChild.querySelector("input")?.focus();
  });
  if (canEdit) controls.append(addButton);
  if (controls.childElementCount) section.append(controls);

  const wrap = element("div", undefined, "scroll-table");
  const table = element("table");
  const head = element("thead");
  const headers = element("tr");
  const labels = block.columns.map(column => column.label);
  if (canEdit) labels.push("관리");
  for (const label of labels) {
    const th = element("th", label);
    th.scope = "col";
    headers.append(th);
  }
  head.append(headers);
  table.append(head, body);
  wrap.append(table);
  section.append(wrap);
  draw();
}

function renderForm(block, section) {
  const form = element("form");
  const key = dataKey(block);
  const values = state.forms[key] ?? {};
  for (const field of block.fields) {
    const label = element("label", undefined, "field");
    label.append(element("span", field.label + (field.required ? " *" : "")));
    const type = field.type ?? "text";
    const control = element(type === "textarea" ? "textarea" : type === "select" ? "select" : "input");
    if (control.tagName === "INPUT") control.type = type;
    if (type === "select") {
      control.append(element("option", "선택"));
      control.options[0].value = "";
      for (const value of field.options) control.append(element("option", value));
    }
    const value = values[field.id] ?? field.value;
    if (type === "checkbox") control.checked = value === true;
    else control.value = value ?? "";
    control.required = field.required === true;
    control.addEventListener("input", () => {
      values[field.id] = type === "checkbox" ? control.checked : control.value;
      state.forms[key] = values;
    });
    label.append(control);
    form.append(label);
  }
  const submit = element("button", block.submitLabel ?? "확인", "primary");
  submit.type = "submit";
  form.append(submit);
  form.addEventListener("submit", event => {
    event.preventDefault();
    if (activeModal) {
      const result = section.querySelector("[role=status]") || element("p", undefined, "project-notes");
      result.setAttribute("role", "status");
      result.textContent = "와이어프레임에 입력 내용을 반영했습니다.";
      section.append(result);
    } else {
      notify("와이어프레임에 입력 내용을 반영했습니다.");
    }
  });
  section.append(form);
}

function renderActions(block, section) {
  const controls = element("div", undefined, "button-row");
  for (const action of block.actions.filter(item => allowed(item.roles))) {
    if (action.kind === "navigate" && !visibleScreens().some(screen => screen.id === action.target)) continue;
    if (action.kind === "modal" && !currentScreen().modals?.some(view => view.id === action.target && allowed(view.roles))) continue;
    controls.append(button(action.label, () => {
      if (action.kind === "navigate") goTo(action.target);
      if (action.kind === "modal") openModal(action.target);
      if (action.kind === "notice") {
        if (activeModal) {
          const result = section.querySelector("[role=status]") || element("p", undefined, "project-notes");
          result.setAttribute("role", "status");
          result.textContent = action.message;
          section.append(result);
        } else notify(action.message);
      }
    }));
  }
  section.append(controls);
}

const blockRenderers = {
  text: renderText,
  list: renderItems,
  timeline: renderItems,
  detail: renderItems,
  metrics: renderItems,
  tree: renderTree,
  table: renderTable,
  form: renderForm,
  actions: renderActions
};
