const REFRESH_INTERVAL_MS = 5000;

async function refreshTiles() {
  const response = await fetch("/api/tiles");
  const tiles = await response.json();

  const container = document.getElementById("tiles");
  container.innerHTML = "";

  for (const tile of tiles) {
    const el = document.createElement("div");
    el.className = tile.error ? "tile tile-error" : "tile";
    el.innerHTML = `
      <div class="tile-title">${tile.title}</div>
      <div class="tile-value">${tile.error ?? tile.value}</div>
    `;
    container.appendChild(el);
  }
}

refreshTiles();
setInterval(refreshTiles, REFRESH_INTERVAL_MS);
