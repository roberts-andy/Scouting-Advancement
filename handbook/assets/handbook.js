(() => {
  const header = document.querySelector(".site-header");
  const panel = document.querySelector(".navigation-panel");
  const compact = window.matchMedia("(max-width: 800px)");

  const measureHeader = () => {
    document.documentElement.style.setProperty("--header-height", `${Math.ceil(header.getBoundingClientRect().height)}px`);
  };
  measureHeader();
  window.addEventListener("resize", measureHeader);

  const updateMenu = () => { panel.open = !compact.matches; };
  updateMenu();
  compact.addEventListener("change", updateMenu);

  const sectionLinks = document.querySelectorAll(".section-link");
  const updateSection = () => {
    for (const link of sectionLinks) {
      const target = new URL(link.href);
      const current = target.pathname === location.pathname && target.hash === location.hash && location.hash !== "";
      if (current) {
        link.setAttribute("aria-current", "location");
        link.closest("details").open = true;
      } else {
        link.removeAttribute("aria-current");
      }
    }
  };
  updateSection();
  window.addEventListener("hashchange", updateSection);
})();
