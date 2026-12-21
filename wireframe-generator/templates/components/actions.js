function previewButton(label, variant) {
  const control = element("button", label, variant);
  control.type = "button";
  control.setAttribute("aria-disabled", "true");
  return control;
}

function renderActions(block, section) {
  const controls = element("div", undefined, "button-row");
  for (const action of block.actions.filter(item => allowed(item.roles))) {
    if (action.kind === "navigate" && !visibleScreens().some(screen => screen.id === action.target)) continue;
    if (action.kind === "modal" && !currentScreen().modals?.some(view => view.id === action.target && allowed(view.roles))) continue;
    const variant = action.variant === "default" ? undefined : action.variant;
    if (action.kind === "preview") {
      controls.append(previewButton(action.label, variant));
      continue;
    }
    controls.append(button(action.label, () => {
      if (action.kind === "navigate") goTo(action.target);
      if (action.kind === "modal") openModal(action.target);
      if (action.kind === "close") closeModal();
      if (action.kind === "notice") {
        if (activeModal) {
          const result = section.querySelector("[role=status]") || element("p", undefined, "project-notes");
          result.setAttribute("role", "status");
          result.textContent = action.message;
          section.append(result);
        } else notify(action.message);
      }
    }, variant));
  }
  section.append(controls);
}
