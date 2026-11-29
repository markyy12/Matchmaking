document.addEventListener("DOMContentLoaded", () => {
  const shell = document.getElementById("chatShell");
  if (!shell) return;

  const matchId = shell.dataset.matchId;
  const meId = parseInt(shell.dataset.meId, 10);
  const messagesEl = document.getElementById("chatMessages");
  const form = document.getElementById("chatForm");
  const input = document.getElementById("chatInput");
  const status = document.getElementById("chatStatus");

  let ws;
  let reconnectDelay = 1000;
  let shouldReconnect = true;

  function renderMessage(m) {
    const mine = m.sender_id === meId;
    const row = document.createElement("div");
    row.className = `chat-bubble ${mine ? "mine" : "theirs"}`;
    const time = new Date(m.created_at).toLocaleTimeString([], {
      hour: "2-digit", minute: "2-digit",
    });
    row.innerHTML = `<div class="bubble-body"></div><div class="bubble-time">${time}</div>`;
    row.querySelector(".bubble-body").textContent = m.body;
    messagesEl.appendChild(row);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  async function loadHistory() {
    try {
      const res = await fetch(`/api/chat/${matchId}/`);
      if (!res.ok) return;
      const data = await res.json();
      if (data.ok) data.messages.forEach(renderMessage);
    } catch {}
  }

  function connect() {
    const proto = location.protocol === "https:" ? "wss" : "ws";
    ws = new WebSocket(`${proto}://${location.host}/ws/chat/${matchId}/`);

    ws.addEventListener("open", () => {
      status.textContent = "";
      reconnectDelay = 1000;
    });

    ws.addEventListener("message", (e) => {
      try { renderMessage(JSON.parse(e.data)); } catch {}
    });

    ws.addEventListener("close", () => {
      if (!shouldReconnect) return;
      status.textContent = "Reconnecting…";
      setTimeout(connect, reconnectDelay);
      reconnectDelay = Math.min(reconnectDelay * 2, 15000);
    });

    ws.addEventListener("error", () => {
      status.textContent = "Connection error.";
    });
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const body = input.value.trim();
    if (!body || ws.readyState !== WebSocket.OPEN) return;
    ws.send(JSON.stringify({ body }));
    input.value = "";
    input.focus();
  });

  loadHistory().then(connect);

  window.addEventListener("beforeunload", () => {
    shouldReconnect = false;
    if (ws) ws.close();
  });
});