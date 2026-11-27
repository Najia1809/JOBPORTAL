// chatbot.js - controls the chat window. It sends the message to /chatbot and shows the answer.
// Everything is added with textContent (not innerHTML), so nobody can inject html in the chat.
(function () {
  var fab = document.getElementById("chatFab");
  var panel = document.getElementById("chatPanel");
  if (!fab || !panel) return;

  var body = document.getElementById("chatBody");
  var form = document.getElementById("chatForm");
  var input = document.getElementById("chatInput");
  var suggest = document.getElementById("chatSuggest");
  var tokenMeta = document.querySelector('meta[name="csrf-token"]');
  var started = false;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }
  function scrollDown() { body.scrollTop = body.scrollHeight; }
  function addMessage(text, who) {
    var m = el("div", "msg " + who, text);
    body.appendChild(m);
    scrollDown();
    return m;
  }

  function addJobs(jobs) {
    jobs.forEach(function (job) {
      var a = el("a", "chat-job");
      a.href = job.url;
      a.appendChild(el("b", "", job.title));
      a.appendChild(el("span", "", job.company + " - " + job.city));
      a.appendChild(document.createElement("br"));
      a.appendChild(el("span", "", job.type + " | " + job.salary));
      body.appendChild(a);
    });
    scrollDown();
  }

  function setSuggestions(list) {
    suggest.textContent = "";
    (list || []).forEach(function (text) {
      var b = el("button", "", text);
      b.type = "button";
      b.addEventListener("click", function () { send(text); });
      suggest.appendChild(b);
    });
  }

  function open() {
    panel.classList.add("open");
    if (!started) {
      started = true;
      send("hello", true);
    }
    input.focus();
  }
  function close() { panel.classList.remove("open"); }

  fab.addEventListener("click", function () { panel.classList.contains("open") ? close() : open(); });
  document.getElementById("chatClose").addEventListener("click", close);

  function send(text, silent) {
    text = text.trim();
    if (!text) return;
    if (!silent) addMessage(text, "user");
    input.value = "";

    var typing = el("div", "msg bot");
    var dots = el("span", "typing");
    dots.appendChild(document.createElement("i"));
    dots.appendChild(document.createElement("i"));
    dots.appendChild(document.createElement("i"));
    typing.appendChild(dots);
    body.appendChild(typing);
    scrollDown();

    fetch(panel.dataset.url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRFToken": tokenMeta ? tokenMeta.content : "" },
      body: JSON.stringify({ message: text })
    })
      .then(function (r) { return r.json(); })
      .then(function (data) {
        typing.remove();
        addMessage(data.reply, "bot");
        addJobs(data.jobs || []);
        if (data.link) {
          var a = el("a", "chat-more", data.link.label + " →");
          a.href = data.link.url;
          body.appendChild(a);
        }
        setSuggestions(data.suggestions);
        scrollDown();
      })
      .catch(function () {
        typing.remove();
        addMessage("Sorry, something went wrong. Please try again.", "bot");
      });
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    send(input.value);
  });
})();
