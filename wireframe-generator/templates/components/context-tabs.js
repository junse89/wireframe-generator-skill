function renderContextTabs(block, section) {
  const list = element("ul", undefined, "context-tabs");
  list.setAttribute("aria-label", block.title ?? "현재 화면과 주변 탭");
  for (const item of block.tabs) {
    const tab = element("li", item.label);
    if (item.id === block.current) tab.setAttribute("aria-current", "page");
    list.append(tab);
  }
  section.append(list);
}
