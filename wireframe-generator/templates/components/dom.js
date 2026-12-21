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

function searchField(label, control) {
  const field = element("label", undefined, "search-field");
  field.append(element("span", label), control);
  return field;
}

function cellAlignment(value) {
  const text = String(value ?? "").trim();
  const number = /^[+-]?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?\s*(?:%|원|명|건)?$/;
  const date = /^\d{4}[-./]\d{1,2}(?:[-./]\d{1,2})?(?:[ T]\d{1,2}:\d{2}(?::\d{2})?)?$/;
  return number.test(text) || date.test(text) ? "center" : "left";
}
