async function sendQuery() {
  const queryInput = document.getElementById("query");
  const query = queryInput.value.trim();

  if (!query) {
    alert("Please enter a query.");
    return;
  }

  try {
    const res = await fetch("http://127.0.0.1:8000/api/process", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query })
    });

    const data = await res.json();
    console.log("API Response:", data); // DEBUG LOG

    // Show response card
    const responseCard = document.getElementById("response-card");
    responseCard.classList.remove("hidden");

    // Update domain
    document.getElementById("domain").textContent =
      "Domain: " + data.domain;

    // Update urgency badge
    const urgencyEl = document.getElementById("urgency");
    urgencyEl.textContent = "Urgency: " + data.urgency;
    urgencyEl.className = data.urgency; // high / medium / low

    // Update answer text
    document.getElementById("answer").textContent = data.response;

  } catch (err) {
    console.error("Error:", err);
    alert("Something went wrong. Check console.");
  }
}
