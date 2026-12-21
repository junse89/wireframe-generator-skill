function renderText(block, section) {
  section.append(element("p", block.text, "preline"));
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
