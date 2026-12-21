const viewDialog = byId("view-dialog");
let activeModal = null;
let dialogInvoker = null;
let modalReviewOpen = true;

function isReviewOpen() {
  return activeModal ? modalReviewOpen : state.reviewOpen;
}

function toggleReview() {
  if (activeModal) modalReviewOpen = !modalReviewOpen;
  else state.reviewOpen = !state.reviewOpen;
}

function openModal(id) {
  const view = currentScreen().modals?.find(item => item.id === id && allowed(item.roles));
  if (!view) return;
  if (!viewDialog.open) {
    dialogInvoker = document.activeElement;
    modalReviewOpen = true;
  }
  activeModal = view;
  byId("dialog-title").textContent = view.title;
  const sections = renderBlocks(view, byId("dialog-content"));
  // The surrounding navigation and review panel remain usable.
  main.inert = true;
  renderReview(view, sections, view);
  syncReview();
  if (!viewDialog.open) viewDialog.show();
  viewDialog.scrollTop = 0;
  byId("close-dialog").focus({ preventScroll: true });
}

function closeModal({ restoreFocus = true } = {}) {
  if (!activeModal) return;
  const invoker = dialogInvoker;
  activeModal = null;
  dialogInvoker = null;
  if (viewDialog.open) viewDialog.close();
  byId("dialog-content").replaceChildren();
  main.inert = false;
  renderReview(currentScreen(), mainSections);
  syncReview();
  if (restoreFocus) (invoker?.isConnected ? invoker : main).focus({ preventScroll: true });
}

function setupModal() {
  byId("close-dialog").addEventListener("click", () => closeModal());
  viewDialog.addEventListener("close", () => {
    if (!viewDialog.open) closeModal();
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && !event.defaultPrevented && !saveDialog.open && viewDialog.open) {
      event.preventDefault();
      closeModal();
    }
  });
}
