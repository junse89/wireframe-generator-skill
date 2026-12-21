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
