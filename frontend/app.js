const messages = document.getElementById("messages");
const input = document.getElementById("chat-input");
const form = document.getElementById("chat-form");

function novaHeaders(extra = {}) {
  return {
    "X-NOVA-Key": sessionStorage.getItem("nova-api-key") || "",
    ...extra
  };
}

function addMessage(role, text) {
  const item = document.createElement("div");
  item.className = `message ${role}`;
  item.innerHTML = `<span>${role === "user" ? "OPERATOR" : "NOVA"}</span><p></p>`;
  item.querySelector("p").textContent = text;
  messages.appendChild(item);
  messages.scrollTop = messages.scrollHeight;
  if (role === "nova" && "speechSynthesis" in window) {
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1;
    window.speechSynthesis.speak(utterance);
  }
}

async function sendMessage(text) {
  if (!text.trim()) return;
  let novaKey = sessionStorage.getItem("nova-api-key") || "";
  addMessage("user", text);
  input.value = "";
  document.getElementById("core-status").textContent = "thinking";
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-NOVA-Key": novaKey
      },
      body: JSON.stringify({message: text})
    });
    const data = await response.json();
    if (response.status === 401) {
      const key = window.prompt("Enter the NOVA API key");
      if (key) {
        sessionStorage.setItem("nova-api-key", key);
        if (messages.lastElementChild) {
          messages.lastElementChild.remove();
        }
        return sendMessage(text);
      }
      throw new Error("NOVA API authentication is required");
    }
    if (!response.ok) throw new Error(data.detail || "Request failed");
    addMessage("nova", data.response);
  } catch (error) {
    addMessage("nova", error.message);
  } finally {
    document.getElementById("core-status").textContent = "ready";
  }
}

form.addEventListener("submit", event => {
  event.preventDefault();
  sendMessage(input.value);
});

document.getElementById("clear-chat").addEventListener("click", () => {
  messages.replaceChildren();
});

document.querySelectorAll(".action").forEach(button => {
  if (button.dataset.command) {
    button.addEventListener("click", () => sendMessage(button.dataset.command));
  }
});

const voiceButton = document.getElementById("voice-button");
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

if (SpeechRecognition) {
  const recognition = new SpeechRecognition();
  recognition.continuous = false;
  recognition.interimResults = false;
  recognition.lang = "en-US";

  voiceButton.addEventListener("click", () => {
    voiceButton.textContent = "Listening...";
    recognition.start();
  });

  recognition.addEventListener("result", event => {
    const transcript = event.results[0][0].transcript;
    input.value = transcript;
    sendMessage(transcript);
  });

  recognition.addEventListener("end", () => {
    voiceButton.textContent = "Start voice listening";
  });
} else {
  voiceButton.textContent = "Voice unavailable";
  voiceButton.disabled = true;
}

async function fetchPrivate(path) {
  const response = await fetch(path, {headers: novaHeaders()});
  if (response.status === 401) {
    const key = window.prompt("Enter the NOVA API key");
    if (key) {
      sessionStorage.setItem("nova-api-key", key);
      return fetchPrivate(path);
    }
  }
  if (!response.ok) throw new Error((await response.json()).detail || "Request failed");
  return response.json();
}

function renderRows(items) {
  if (!items.length) return '<div class="workspace-row">No records found.</div>';
  return items.map((item, index) => {
    const title = item.title || item.content || item.name || item.action || `Item ${index + 1}`;
    const detail = item.status || item.category || item.message || item.responsibility || "";
    return `<div class="workspace-row"><b>${escapeHtml(String(title))}</b><br>${escapeHtml(String(detail))}</div>`;
  }).join("");
}

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, character => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[character]));
}

async function openPanel(panel) {
  document.querySelectorAll(".nav").forEach(button => button.classList.toggle("active", button.dataset.panel === panel));
  const workspace = document.getElementById("workspace-panel");
  const title = document.getElementById("workspace-title");
  const content = document.getElementById("workspace-content");
  workspace.hidden = false;
  title.textContent = panel.toUpperCase();
  content.textContent = "Loading...";
  try {
    let data;
    if (panel === "tasks") data = await fetchPrivate("/api/tasks");
    if (panel === "memory") data = await fetchPrivate("/api/memory");
    if (panel === "diagnostics") data = await fetchPrivate("/api/diagnostics");
    if (panel === "core") data = await fetchPrivate("/api/agents");
    content.innerHTML = Array.isArray(data) ? renderRows(data) : renderRows([data]);
  } catch (error) {
    content.textContent = error.message;
  }
}

document.querySelectorAll(".nav").forEach(button => {
  button.addEventListener("click", () => openPanel(button.dataset.panel));
});
document.getElementById("close-workspace").addEventListener("click", () => {
  document.getElementById("workspace-panel").hidden = true;
});

async function refreshStatus() {
  try {
    const health = await fetch("/api/health").then(r => r.json());
    document.getElementById("health-status").textContent = health.status === "healthy" ? "All systems nominal" : "Degraded";
    const data = await fetchPrivate("/api/system");
    const values = [
      ["cpu", data.cpu_percent],
      ["memory", data.memory.percent],
      ["disk", data.disk.percent]
    ];
    values.forEach(([name, value]) => {
      document.getElementById(name).textContent = `${value}%`;
      document.getElementById(`${name}-bar`).value = value;
    });
    document.getElementById("processes").textContent = `PROCESS COUNT: ${data.process_count}`;
  } catch {
    document.getElementById("health-status").textContent = "Offline";
  }
}

const hour = new Date().getHours();
const period = hour < 12 ? "morning" : hour < 18 ? "afternoon" : "evening";
document.getElementById("greeting").textContent = `Good ${period}, Operator`;
refreshStatus();
setInterval(refreshStatus, 5000);
