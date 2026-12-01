/** Playback controls for the same-origin Granite Docling V2 feature tour. */
export function setupGranitePreview(root = document) {
  // The full tour opens in a dialog from the hero carousel; without JS the
  // link still opens the tour page itself.
  root.querySelectorAll("[data-granite-dialog]").forEach((dialog) => {
    root.querySelectorAll("[data-granite-open]").forEach((opener) => {
      opener.addEventListener("click", (event) => {
        event.preventDefault();
        dialog.showModal();
      });
    });
    dialog.querySelector("[data-granite-close]")?.addEventListener("click", () => dialog.close());
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) dialog.close();
    });
    // docling.ai/#tour opens the tour directly, for sharing.
    if (location.hash === "#tour") dialog.showModal();
  });

  root.querySelectorAll("[data-granite-preview]").forEach((preview) => {
    const frame = preview.querySelector("[data-granite-frame]");
    const toggle = preview.querySelector("[data-preview-toggle]");
    const replay = preview.querySelector("[data-preview-restart]");
    const expand = preview.querySelector("[data-preview-expand]");
    const seek = preview.querySelector("[data-preview-seek]");
    const time = preview.querySelector("[data-preview-time]");
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
    let player;
    let visible = false;
    let wantsPlaying = !reduceMotion.matches;
    let timer;

    function updateTime() {
      const seconds = player.getState().seconds;
      seek.value = seconds;
      time.value = `0:${String(Math.floor(seconds)).padStart(2, "0")} / 0:50`;
      seek.setAttribute("aria-valuetext", `${Math.floor(seconds)} of 50 seconds`);
    }

    function sync() {
      if (!player) return;
      clearInterval(timer);
      const playing = wantsPlaying && visible && !document.hidden;
      if (playing) {
        player.play();
        timer = setInterval(updateTime, 250);
      } else {
        player.pause();
      }
      toggle.textContent = wantsPlaying ? "Pause" : "Play";
      toggle.setAttribute("aria-label", `${wantsPlaying ? "Pause" : "Play"} the Granite Docling V2 preview`);
      preview.dataset.playing = String(playing);
      updateTime();
    }

    async function connect() {
      const next = frame.contentWindow?.graniteTeaser;
      if (!next || next === player) return;
      await next.ready;
      player = next;
      toggle.disabled = replay.disabled = seek.disabled = false;
      sync();
    }

    frame.addEventListener("load", connect);
    connect();

    toggle.addEventListener("click", () => {
      wantsPlaying = !wantsPlaying;
      sync();
    });
    replay.addEventListener("click", () => {
      player.seek(0);
      wantsPlaying = true;
      sync();
    });
    seek.addEventListener("input", () => {
      player.seek(Number(seek.value));
      wantsPlaying = false;
      sync();
    });
    new IntersectionObserver((entries) => {
      visible = entries.some((entry) => entry.isIntersecting);
      sync();
    }, { threshold: 0.1 }).observe(preview);
    document.addEventListener("visibilitychange", sync);
    reduceMotion.addEventListener("change", () => {
      wantsPlaying = !reduceMotion.matches;
      if (player) player.seek(reduceMotion.matches ? 2 : 0);
      sync();
    });

    if (preview.requestFullscreen && document.fullscreenEnabled) {
      expand.hidden = false;
      expand.addEventListener("click", async () => {
        try {
          if (document.fullscreenElement === preview) await document.exitFullscreen();
          else await preview.requestFullscreen();
        } catch {
          // A denied fullscreen request leaves the inline player usable.
        }
      });
      document.addEventListener("fullscreenchange", () => {
        const enlarged = document.fullscreenElement === preview;
        expand.textContent = enlarged ? "Close" : "Enlarge";
        expand.setAttribute("aria-label", enlarged ? "Close enlarged preview" : "Enlarge the Granite Docling V2 preview");
      });
    }
  });
}
