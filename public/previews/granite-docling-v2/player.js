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
  document.addEventListener("visibilitychange", sync);
  document.querySelector("[data-toggle]").addEventListener("click", () => setPlaying(!wantsPlaying));
  document.querySelector("[data-replay]").addEventListener("click", () => { seek(0); setPlaying(true); });
  reduceMotion.addEventListener("change", () => {
    if (reduceMotion.matches) { seek(2); setPlaying(false); }
  });
})();
