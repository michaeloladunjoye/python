function pick() {
    let names = document.getElementById("names").value
    .split("\n")
    .filter(n => n.trim());
    let winner = names[Math.floor(Math.random() * names.length)];
    document.getElementById("winner").textContent = "Winner: " + (winner || "None");
  }