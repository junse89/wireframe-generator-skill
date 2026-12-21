function renderTable(block, section) {
  const key = dataKey(block);
  const canEdit = block.editable && allowed(block.editableRoles);
  const preview = previewBlocks[key] ?? {};
  const hasSavedRows = Object.hasOwn(state.tables, key);
  const rows = hasSavedRows ? state.tables[key]
    : (preview.sampleRows ?? block.rows ?? []).map(row => ({ ...row }));
  const body = element("tbody");
  const filters = new Map();
  const sortHeaders = new Map();
  const pager = element("div", undefined, "table-pages");
  const previous = button("이전 페이지", () => { page--; draw(); });
  const next = button("다음 페이지", () => { page++; draw(); });
  const position = element("span");
  const pageSize = block.pageSize || 0;
  const collator = new Intl.Collator("ko", { numeric: true, sensitivity: "base" });
  let query = "";
  let page = 0;
  let sortColumn = "";
  let direction = 1;

  function rememberRows() {
    state.tables[key] = rows;
  }

  function draw() {
    body.replaceChildren();
    let entries = rows.map((row, index) => ({row, index})).filter(({row}) =>
      block.columns.some(column => (row[column.id] ?? "").toLowerCase().includes(query)) &&
      [...filters].every(([key, select]) => !select.value || row[key] === select.value));
    if (sortColumn) {
      entries.sort((a, b) => {
        const left = a.row[sortColumn] ?? "";
        const right = b.row[sortColumn] ?? "";
        const kind = preview.columns?.[sortColumn]?.kind;
        if (["amount", "count", "extension"].includes(kind)) {
          const number = value => Number(value.replace(/[^0-9.\-]/g, ""));
          const difference = number(left) - number(right);
          if (left && right && Number.isFinite(difference)) return direction * difference;
        }
        return direction * collator.compare(left, right);
      });
    }
    const pageCount = pageSize ? Math.max(1, Math.ceil(entries.length / pageSize)) : 1;
    page = Math.min(page, pageCount - 1);
    if (pageSize) {
      previous.disabled = page === 0;
      next.disabled = page === pageCount - 1;
      position.textContent = `${page + 1}/${pageCount}페이지`;
      entries = entries.slice(page * pageSize, (page + 1) * pageSize);
    }
    for (const {row, index} of entries) {
      const tr = element("tr");
      for (const column of block.columns) {
        const td = element("td");
        const value = row[column.id] ?? "";
        const format = preview.columns?.[column.id];
        const useDetectedKind = column.kind || (format && format.kind !== "text");
        const align = column.align ?? (useDetectedKind ? format?.align : cellAlignment(value)) ?? "left";
        td.classList.add("align-" + align);
        if (canEdit) {
          const input = element("input");
          input.setAttribute("aria-label", `${index + 1}행 ${column.label}`);
          input.value = value;
          input.addEventListener("input", () => {
            row[column.id] = input.value;
            rememberRows();
          });
          input.addEventListener("change", refreshFilters);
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
          refreshFilters();
          draw();
          addButton.focus();
        });
        remove.setAttribute("aria-label", `${index + 1}행 삭제`);
        td.append(remove);
        tr.append(td);
      }
      body.append(tr);
    }
    if (!body.childElementCount) {
      const tr = element("tr");
      const td = element("td", query || [...filters.values()].some(control => control.value)
        ? "조건에 맞는 항목이 없습니다." : "표에 표시할 항목이 없습니다.");
      td.colSpan = block.columns.length + Number(canEdit);
      tr.append(td);
      body.append(tr);
    }
  }

  function refreshFilters() {
    for (const [key, select] of filters) {
      const selected = select.value;
      const column = block.columns.find(item => item.id === key);
      const values = [...new Set(rows.map(row => row[key]).filter(Boolean))].sort(collator.compare);
      const placeholder = element("option", column.label + " 전체");
      placeholder.value = "";
      select.replaceChildren(placeholder, ...values.map(value => element("option", value)));
      select.value = values.includes(selected) ? selected : "";
    }
  }

  const controls = element("form", undefined, "table-toolbar");
  const search = element("input");
  function applySearch() {
    query = search.value.trim().toLowerCase();
    page = 0;
    draw();
  }
  controls.addEventListener("submit", event => {
    event.preventDefault();
    applySearch();
  });
  if (block.searchable) {
    search.type = "search";
    search.placeholder = "표 검색";
    search.setAttribute("aria-label", (block.title || "표") + " 검색");
    search.addEventListener("input", applySearch);
    controls.append(searchField("검색명", search));
  }
  for (const id of new Set(block.filterColumns ?? [])) {
    const column = block.columns.find(item => item.id === id);
    const select = element("select");
    select.setAttribute("aria-label", column.label + " 필터");
    select.addEventListener("change", () => { page = 0; draw(); });
    filters.set(id, select);
    controls.append(searchField(column.label, select));
  }
  if (block.searchable) {
    const submit = element("button", "검색");
    submit.type = "submit";
    controls.append(submit);
  }
  refreshFilters();
  const addButton = button("행 추가", () => {
    rows.push({});
    rememberRows();
    query = "";
    search.value = "";
    for (const select of filters.values()) select.value = "";
    sortColumn = "";
    for (const header of sortHeaders.values()) header.removeAttribute("aria-sort");
    page = pageSize ? Math.floor((rows.length - 1) / pageSize) : 0;
    draw();
    body.lastElementChild.querySelector("input")?.focus();
  });
  if (canEdit) controls.append(addButton);
  if (controls.childElementCount) section.append(controls);
  if (preview.sampleRows && !block.rows?.length) section.append(element("p", "검토용 가상 데이터", "sample-note"));

  const wrap = element("div", undefined, "data-table-wrap");
  const table = element("table", undefined, "data-table");
  table.setAttribute("aria-label", block.title ?? "데이터 표");
  const head = element("thead");
  const headers = element("tr");
  for (const column of block.columns) {
    const th = element("th");
    th.scope = "col";
    if (block.sortable) {
      sortHeaders.set(column.id, th);
      th.append(button(column.label, () => {
        direction = sortColumn === column.id ? -direction : 1;
        sortColumn = column.id;
        for (const header of sortHeaders.values()) header.removeAttribute("aria-sort");
        th.setAttribute("aria-sort", direction === 1 ? "ascending" : "descending");
        page = 0;
        draw();
      }, "sort-button"));
    } else th.textContent = column.label;
    headers.append(th);
  }
  if (canEdit) {
    const manage = element("th", "관리");
    manage.scope = "col";
    headers.append(manage);
  }
  head.append(headers);
  table.append(head, body);
  wrap.append(table);
  section.append(wrap);
  if (pageSize) {
    pager.append(previous, position, next);
    section.append(pager);
  }
  draw();
}
