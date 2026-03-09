// KrishiSahay Frontend JavaScript

const API_BASE = "";

async function askQuestion() {
  const query = document.getElementById("queryInput").value.trim();
  if (!query) {
    showAlert("Please enter a question first.");
    return;
  }

  const language = document.getElementById("languageSelect").value;
  const location = document.getElementById("locationInput").value.trim();
  const cropType = document.getElementById("cropInput").value.trim();

  setLoading(true);

  try {
    const response = await fetch(`${API_BASE}/query`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query,
        language,
        farmer_location: location || null,
        crop_type: cropType || null
      })
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || "Server error");
    }

    const data = await response.json();
    displayAnswer(data);
  } catch (error) {
    showError(error.message);
  } finally {
    setLoading(false);
  }
}

function displayAnswer(data) {
  const card = document.getElementById("answerCard");
  const content = document.getElementById("answerContent");
  const confidenceBadge = document.getElementById("confidenceBadge");
  const sourcesList = document.getElementById("sourcesList");
  const relatedList = document.getElementById("relatedList");

  // Set answer
  content.textContent = data.answer;

  // Set confidence
  const pct = Math.round((data.confidence || 0.8) * 100);
  confidenceBadge.textContent = `Confidence: ${pct}%`;
  confidenceBadge.style.background = pct > 70 ? "#d1fae5" : "#fef3c7";
  confidenceBadge.style.color = pct > 70 ? "#065f46" : "#92400e";

  // Sources
  sourcesList.innerHTML = "";
  if (data.sources && data.sources.length > 0) {
    data.sources.forEach(src => {
      const tag = document.createElement("span");
      tag.className = "source-tag";
      tag.textContent = `${src.title || src.source} (${Math.round((src.relevance || 0.8) * 100)}%)`;
      sourcesList.appendChild(tag);
    });
  }

  // Related queries
  relatedList.innerHTML = "";
  if (data.related_queries && data.related_queries.length > 0) {
    data.related_queries.forEach(rq => {
      const btn = document.createElement("button");
      btn.className = "related-btn";
      btn.textContent = `🔍 ${rq}`;
      btn.onclick = () => {
        document.getElementById("queryInput").value = rq;
        askQuestion();
      };
      relatedList.appendChild(btn);
    });
  }

  // Show card with smooth scroll
  card.style.display = "block";
  card.scrollIntoView({ behavior: "smooth", block: "start" });
}

function quickQuery(text) {
  document.getElementById("queryInput").value = text;
  askQuestion();
}

function clearForm() {
  document.getElementById("queryInput").value = "";
  document.getElementById("locationInput").value = "";
  document.getElementById("cropInput").value = "";
  document.getElementById("answerCard").style.display = "none";
}

function setLoading(isLoading) {
  const btn = document.getElementById("askBtn");
  const btnText = document.getElementById("btnText");
  const btnLoader = document.getElementById("btnLoader");

  btn.disabled = isLoading;
  btnText.style.display = isLoading ? "none" : "inline";
  btnLoader.style.display = isLoading ? "inline" : "none";

  if (isLoading) {
    btnLoader.classList.add("loading-pulse");
  } else {
    btnLoader.classList.remove("loading-pulse");
  }
}

function showAlert(msg) {
  alert(msg);
}

function showError(msg) {
  const card = document.getElementById("answerCard");
  const content = document.getElementById("answerContent");
  content.textContent = `⚠️ Error: ${msg}\n\nPlease check your connection and try again.`;
  card.style.display = "block";
}

// Voice input
function startVoice() {
  if (!("webkitSpeechRecognition" in window) && !("SpeechRecognition" in window)) {
    alert("Voice input is not supported in this browser. Please use Chrome.");
    return;
  }

  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const recognition = new SpeechRecognition();
  const lang = document.getElementById("languageSelect").value;

  const langMap = {
    "en": "en-IN", "hi": "hi-IN", "te": "te-IN", "ta": "ta-IN",
    "kn": "kn-IN", "mr": "mr-IN", "gu": "gu-IN", "pa": "pa-IN", "bn": "bn-IN"
  };
  recognition.lang = langMap[lang] || "en-IN";
  recognition.continuous = false;
  recognition.interimResults = false;

  recognition.onstart = () => {
    document.querySelector(".btn-voice").textContent = "🔴";
  };

  recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    document.getElementById("queryInput").value = transcript;
    document.querySelector(".btn-voice").textContent = "🎙️";
    askQuestion();
  };

  recognition.onerror = () => {
    document.querySelector(".btn-voice").textContent = "🎙️";
    alert("Voice recognition failed. Please try again.");
  };

  recognition.onend = () => {
    document.querySelector(".btn-voice").textContent = "🎙️";
  };

  recognition.start();
}

// Check online/offline status
function updateStatus() {
  const badge = document.getElementById("statusBadge");
  if (navigator.onLine) {
    badge.textContent = "🟢 Online";
  } else {
    badge.textContent = "🔴 Offline";
  }
}

window.addEventListener("online", updateStatus);
window.addEventListener("offline", updateStatus);

// Allow Enter key to submit
document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("queryInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && e.ctrlKey) {
      askQuestion();
    }
  });
  updateStatus();
});
