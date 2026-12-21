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
