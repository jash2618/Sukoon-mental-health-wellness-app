async function searchSongs() {
    const query = document.getElementById("searchInput").value;

    if (!query) return;

    const res = await fetch(`http://localhost:3000/search?q=${query}`);
    const data = await res.json();

    const resultsDiv = document.getElementById("results");
    resultsDiv.innerHTML = "";

    data.forEach(track => {
        const div = document.createElement("div");
        div.innerHTML = `
            <p><strong>${track.name}</strong> - ${track.artist}</p>
            <button onclick="playSong('${track.url}')">Play</button>
        `;
        resultsDiv.appendChild(div);
    });
}

function playSong(url) {
    const embedUrl = url.replace("track", "embed/track");

    const player = document.getElementById("player");

    player.innerHTML = `
        <iframe src="${embedUrl}" 
        width="300" height="80" 
        frameborder="0" 
        allow="autoplay; encrypted-media">
        </iframe>
    `;
}
let selectedMood = "😊";
document.addEventListener("DOMContentLoaded", () => {
    const saveBtn = document.getElementById("saveEntryBtn");
    const diaryText = document.getElementById("diaryText");
    const savedEntries = document.getElementById("savedEntries");
    const emojis = document.querySelectorAll(".emoji-btn");

    emojis.forEach(emoji => {
        emoji.addEventListener("click", () => {
            selectedMood = emoji.textContent;
        });
    });
    saveBtn.addEventListener("click", () => {
        const text = diaryText.value.trim();

        if (text === "") {
            alert("Write something before saving.");
            return;
        }

        const entry = {
            mood: selectedMood,
            text: text,
            date: new Date().toLocaleString()
        };

        let entries = JSON.parse(localStorage.getItem("ventEntries")) || [];
        entries.unshift(entry);
        localStorage.setItem("ventEntries", JSON.stringify(entries));

        diaryText.value = "";
        displayEntries();
    });

    function displayEntries() {
        let entries = JSON.parse(localStorage.getItem("ventEntries")) || [];
        savedEntries.innerHTML = "";

        entries.forEach((entry, index) => {
            const card = document.createElement("div");
            card.classList.add("entry-card");

            card.innerHTML = `
                <button class="delete-btn" onclick="deleteEntry(${index})">×</button>
                <h3>${entry.mood}</h3>
                <p>${entry.text}</p>
                <small>${entry.date}</small>
            `;

            savedEntries.appendChild(card);
        });
    }

    displayEntries();
});

function deleteEntry(index) {
    let entries = JSON.parse(localStorage.getItem("ventEntries")) || [];
    entries.splice(index, 1);
    localStorage.setItem("ventEntries", JSON.stringify(entries));

    const savedEntries = document.getElementById("savedEntries");
    savedEntries.innerHTML = "";

    entries.forEach((entry, index) => {
        const card = document.createElement("div");
        card.classList.add("entry-card");

        card.innerHTML = `
            <button class="delete-btn" onclick="deleteEntry(${index})">×</button>
            <h3>${entry.mood}</h3>
            <p>${entry.text}</p>
            <small>${entry.date}</small>
        `;

        savedEntries.appendChild(card);
    });
}