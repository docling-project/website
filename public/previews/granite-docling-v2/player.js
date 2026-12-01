/** The original CSS timeline, fitted to its viewport without an editor runtime. */
(() => {
  const artboard = document.querySelector("#teaser-artboard");
  const viewport = document.querySelector(".teaser-viewport");
  const embedded = window.parent !== window;
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  document.body.dataset.embedded = String(embedded);
  document.documentElement.dataset.enhanced = "true";

  function fit() {
    artboard.style.setProperty("--preview-scale", Math.min(viewport.clientWidth, viewport.clientHeight) / 1080);
  }
  new ResizeObserver(fit).observe(viewport);
  fit();

  const animations = artboard.getAnimations({ subtree: true });
  const clock = artboard.querySelector(".bar").getAnimations()[0];
  let wantsPlaying = false;
  animations.forEach((animation) => animation.pause());

  function seek(seconds) {
    const milliseconds = Math.max(0, Math.min(49.99, seconds)) * 1000;
    animations.forEach((animation) => { animation.currentTime = milliseconds; });
  }
  function sync() {
    animations.forEach((animation) => {
      if (wantsPlaying && !document.hidden) animation.play();
      else animation.pause();
    });
    document.querySelector("[data-toggle]").textContent = wantsPlaying ? "Pause" : "Play";
  }
  function setPlaying(next) {
    wantsPlaying = next;
    sync();
  }
  const firstImage = artboard.querySelector("img.hero");
  const ready = Promise.all([
    document.fonts.ready,
    firstImage.decode().catch(() => {}),
  ]).then(() => {
    seek(reduceMotion.matches ? 2 : 0);
    setPlaying(!embedded && !reduceMotion.matches);
  });
  window.graniteTeaser = Object.freeze({
    ready,
    play: () => setPlaying(true),
    pause: () => setPlaying(false),
    seek,
    getState: () => ({ seconds: ((clock.currentTime ?? 0) % 50000) / 1000, playing: wantsPlaying && !document.hidden }),
  });
  // Standalone page: the progress line becomes a slider (click, drag, keys).
  // Embedded, the host page provides its own timeline instead.
  if (!embedded) {
    const track = clock.effect.target.parentElement;
    const slider = document.createElement("div");
    slider.className = "teaser-scrub";
    slider.tabIndex = 0;
    slider.setAttribute("role", "slider");
    slider.setAttribute("aria-label", "Tour position");
    slider.setAttribute("aria-valuemin", "0");
    slider.setAttribute("aria-valuemax", "50");
    slider.innerHTML = '<span class="teaser-scrub-thumb"></span>';
    viewport.append(slider);
    const thumb = slider.firstElementChild;

    function place() {
      const box = track.getBoundingClientRect();
      const host = viewport.getBoundingClientRect();
      slider.style.left = `${box.left - host.left}px`;
      slider.style.width = `${box.width}px`;
      slider.style.top = `${box.top - host.top + box.height / 2}px`;
    }
    function render() {
      const seconds = ((clock.currentTime ?? 0) % 50000) / 1000;
      thumb.style.left = `${(seconds / 50) * 100}%`;
      slider.setAttribute("aria-valuenow", seconds.toFixed(1));
      slider.setAttribute("aria-valuetext", `${Math.floor(seconds)} of 50 seconds`);
      requestAnimationFrame(render);
    }
    function secondsAt(event) {
      const box = slider.getBoundingClientRect();
      return Math.max(0, Math.min(1, (event.clientX - box.left) / box.width)) * 50;
    }

    let resume = false;
    slider.addEventListener("pointerdown", (event) => {
      resume = wantsPlaying;
      slider.setPointerCapture(event.pointerId);
      slider.dataset.dragging = "true";
      setPlaying(false);
      seek(secondsAt(event));
    });
    slider.addEventListener("pointermove", (event) => {
      if (slider.dataset.dragging === "true") seek(secondsAt(event));
    });
    const release = () => {
      if (slider.dataset.dragging !== "true") return;
      delete slider.dataset.dragging;
      if (resume) setPlaying(true);
    };
    slider.addEventListener("pointerup", release);
    slider.addEventListener("pointercancel", release);
    slider.addEventListener("keydown", (event) => {
      const now = ((clock.currentTime ?? 0) % 50000) / 1000;
      const step = { ArrowLeft: -2, ArrowDown: -2, ArrowRight: 2, ArrowUp: 2, PageDown: -10, PageUp: 10 }[event.key];
      if (step !== undefined) seek(now + step);
      else if (event.key === "Home") seek(0);
      else if (event.key === "End") seek(49.99);
      else return;
      event.preventDefault();
    });

    new ResizeObserver(place).observe(viewport);
    place();
    requestAnimationFrame(render);
  }

  document.addEventListener("visibilitychange", sync);
  document.querySelector("[data-toggle]").addEventListener("click", () => setPlaying(!wantsPlaying));
  document.querySelector("[data-replay]").addEventListener("click", () => { seek(0); setPlaying(true); });
  reduceMotion.addEventListener("change", () => {
    if (reduceMotion.matches) { seek(2); setPlaying(false); }
  });
})();
