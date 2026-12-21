function renderForm(block, section) {
  const form = element("form");
  const key = dataKey(block);
  const values = state.forms[key] ?? {};
  const wide = previewBlocks[key]?.wideFields ?? [];
  for (const field of block.fields) {
    const label = element("label", undefined, "field");
    if (wide.includes(field.id)) label.classList.add("field-wide");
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
    if (block.submitTo) {
      submitTableRow(block, form, key);
      return;
    }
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

function submitTableRow(block, form, formKey) {
  const {target, mapping} = block.submitTo;
  const table = currentScreen().blocks.find(item => item.id === target && allowed(item.roles));
  if (!table) return;
  const fields = Object.fromEntries(block.fields.map((field, index) => [field.id, form.elements[index]]));
  const row = Object.fromEntries(Object.entries(mapping).map(([column, field]) => {
    const control = fields[field];
    return [column, control.type === "checkbox" ? (control.checked ? "예" : "아니요") : control.value];
  }));
  const tableKey = dataKey(table);
  const rows = state.tables[tableKey] ?? previewBlocks[tableKey]?.sampleRows ?? table.rows ?? [];
  state.tables[tableKey] = [row, ...rows.map(item => ({ ...item }))];
  delete state.forms[formKey];
  closeModal({ restoreFocus: false });
  render();
  main.focus();
  notify("목록에 추가했습니다.");
}
