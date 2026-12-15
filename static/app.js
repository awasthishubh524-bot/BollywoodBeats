const form = document.getElementById("searchForm");
const input = document.getElementById("movieInput");
const section = document.getElementById("movieSection");
const grid = document.getElementById("songGrid");
const errorBox = document.getElementById("errorMessage");
const modal = document.getElementById("playerModal");
const iframe = document.getElementById("youtubePlayer");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const movie = input.value.trim();
  if (!movie) return;
  section.classList.remove("hidden");
  grid.innerHTML = '<div class="loading">Finding soundtrack<span>...</span></div>';
  errorBox.textContent = "";
  document.getElementById("movieInfo").innerHTML = "";
  try {
    const response = await fetch(`/search?movie=${encodeURIComponent(movie)}`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Search failed.");
    const m = data.movie;
    document.getElementById("movieInfo").innerHTML = `
      ${m.poster ? `<img src="${escapeHtml(m.poster)}" alt="Movie poster">` : '<div class="poster-placeholder">♪</div>'}
      <div><p class="eyebrow">MOVIE</p><h2>${escapeHtml(m.title)} ${m.year ? `(${escapeHtml(m.year)})` : ""}</h2><p>${escapeHtml(m.overview || "Explore music videos related to this movie.")}</p></div>`;
    document.getElementById("resultCount").textContent = `${data.songs.length} videos`;
    if (data.error) errorBox.textContent = data.error;
    if (!data.songs.length) {
      grid.innerHTML = '<p class="muted">No videos found. Check your API key or try another movie name.</p>';
      return;
    }
    grid.innerHTML = data.songs.map(song => `
      <article class="song-card">
        <button class="thumbnail-button" data-play="${escapeHtml(song.video_id)}" data-title="${escapeHtml(song.title)}">
          <img src="${escapeHtml(song.thumbnail)}" alt=""><span class="play-overlay">▶</span>
        </button>
        <div class="song-body"><h3>${escapeHtml(song.title)}</h3><p>${escapeHtml(song.channel)}</p>
          <div class="card-actions"><button class="play-link" data-play="${escapeHtml(song.video_id)}" data-title="${escapeHtml(song.title)}">▶ Play</button>
          <button class="save-btn" data-song='${JSON.stringify(song).replace(/'/g, "&#39;")}' data-movie="${escapeHtml(movie)}">＋ Save</button></div>
        </div>
      </article>`).join("");
    grid.querySelectorAll("[data-play]").forEach(btn => btn.addEventListener("click", () => playVideo(btn.dataset.play, btn.dataset.title)));
    grid.querySelectorAll(".save-btn").forEach(btn => btn.addEventListener("click", () => saveSong(btn)));
  } catch (error) {
    grid.innerHTML = "";
    errorBox.textContent = error.message;
  }
});

function playVideo(id, title) {
  document.getElementById("playerTitle").textContent = title;
  iframe.src = `https://www.youtube.com/embed/${encodeURIComponent(id)}?autoplay=1`;
  modal.classList.remove("hidden");
}
function closePlayer() {
  modal.classList.add("hidden");
  iframe.src = "";
}
document.getElementById("closePlayer").addEventListener("click", closePlayer);
modal.addEventListener("click", e => { if (e.target === modal) closePlayer(); });

async function saveSong(button) {
  const song = JSON.parse(button.dataset.song.replace(/&#39;/g, "'"));
  const response = await fetch("/favorite", {
    method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({...song, movie_name: button.dataset.movie})
  });
  const data = await response.json();
  button.textContent = response.ok ? "✓ Saved" : "Try again";
  button.disabled = true;
  alert(data.message || data.error);
}
function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
