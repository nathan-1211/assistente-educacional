// Todo texto entra na página por textContent: a resposta do modelo nunca é interpretada como HTML.
const messages = document.getElementById("messages");
const form = document.getElementById("form");
const input = document.getElementById("input");
const send = document.getElementById("send");
const sessionId = crypto.randomUUID(); // a conversa não é gravada: recarregar a página apaga tudo

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function renderAnswer(bubble, { answer, sources = [], notice = "" }) {
  bubble.replaceChildren();
  answer.split("```").forEach((part, i) => {
    const isCode = i % 2 === 1;
    const text = isCode ? part.replace(/^[\w-]*\n/, "") : part.trim();
    if (!text) return;
    if (isCode) return bubble.append(element("pre", "", text.replace(/\n$/, "")));
    const paragraph = element("p");
    text.split("`").forEach((piece, j) => paragraph.append(j % 2 ? element("code", "", piece) : piece));
    bubble.append(paragraph);
  });
  if (sources.length) {
    const list = element("div", "sources", "Fontes:");
    for (const source of sources) {
      const isLink = /^https:\/\/(docs|api)\.flutter\.dev\//.test(source);
      const chip = element(isLink ? "a" : "span", "", source);
      if (isLink) Object.assign(chip, { href: source, target: "_blank", rel: "noopener noreferrer" });
      list.append(chip);
    }
    bubble.append(list);
  }
  if (notice) bubble.append(element("div", "notice", notice));
}

async function ask(question) {
  document.getElementById("welcome")?.remove();
  messages.append(element("div", "message user", question));
  const bubble = element("div", "message bot");
  bubble.append(element("p", "waiting", "Consultando as fontes. Pode levar um minuto."));
  messages.append(bubble);
  messages.scrollTop = messages.scrollHeight;
  send.disabled = true;
  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: question, session_id: sessionId }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Não foi possível responder.");
    renderAnswer(bubble, data);
  } catch (error) {
    renderAnswer(bubble, { answer: error instanceof TypeError ? "O serviço local não respondeu." : error.message });
  }
  send.disabled = false;
  bubble.scrollIntoView({ block: "start" });
}

function resize() {
  input.style.height = "auto";
  input.style.height = `${input.scrollHeight}px`;
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const question = input.value.trim();
  if (!question || send.disabled) return;
  input.value = "";
  resize();
  ask(question);
});
input.addEventListener("input", resize);
input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    form.requestSubmit();
  }
});
for (const button of document.querySelectorAll(".suggestions button")) {
  button.addEventListener("click", () => { if (!send.disabled) ask(button.textContent); });
}
