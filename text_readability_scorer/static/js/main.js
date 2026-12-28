document.addEventListener("DOMContentLoaded", () => {
    const textInput = document.getElementById("textInput");
    const wordCount = document.getElementById("wordCount");
    const charCount = document.getElementById("charCount");
    const clearButton = document.getElementById("clearButton");
    const sampleButtons = document.querySelectorAll(".sample-btn");

    const samples = {
        clear: "Clear writing helps people understand information quickly. Use short sentences, familiar words, and specific examples. Break complicated ideas into smaller sections. This approach makes professional documents easier to read without reducing their meaning.",
        news: "The city council announced on Tuesday that the new public library will open next month, bringing free internet access, study rooms, and community programs to thousands of residents in the northern district. Officials said the project finished ahead of schedule and under budget.",
        academic: "The implementation of computational linguistic methodologies facilitates the quantitative evaluation of textual complexity, notwithstanding the inherent variability associated with genre-specific lexical distribution and syntactic construction patterns observed across heterogeneous corpora.",
        urdu: "Mera naam Ahmed hai aur main Lahore mein rehta hoon. Mujhe parhna bahut pasand hai kyunki kitabein humein nayi baatein sikhati hain. Har roz main school jata hoon aur apne doston ke saath khelta hoon.",
        story: "Once upon a time, a little cat named Milo lived in a small house near the river. Every morning, Milo ran to the garden to play with the butterflies. One sunny day, he found a shiny red ball under the big tree, and he was very happy."
    };

    function updateCounters() {
        if (!textInput) return;
        const text = textInput.value.trim();
        const words = text ? text.match(/[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*/g) || [] : [];
        wordCount.textContent = words.length;
        charCount.textContent = textInput.value.length;
    }

    if (textInput) {
        textInput.addEventListener("input", updateCounters);
        updateCounters();
    }

    if (clearButton) {
        clearButton.addEventListener("click", () => {
            textInput.value = "";
            textInput.focus();
            updateCounters();
        });
    }

    sampleButtons.forEach(button => {
        button.addEventListener("click", () => {
            textInput.value = samples[button.dataset.sample] || samples.clear;
            textInput.focus();
            updateCounters();
        });
    });

    const readAloudButton = document.getElementById("readAloudButton");
    if (readAloudButton && "speechSynthesis" in window) {
        readAloudButton.addEventListener("click", () => {
            const el = document.getElementById("heatmapText");
            if (!el) return;
            speechSynthesis.cancel();
            speechSynthesis.speak(new SpeechSynthesisUtterance(el.innerText));
        });
    }

    if (window.historyTrend && typeof Chart !== "undefined") {
        new Chart(document.getElementById("trendChart"), {
            type: "line",
            data: { labels: window.historyTrend.map((_, i) => "#" + (i + 1)),
                datasets: [{ label: "Flesch Reading Ease", data: window.historyTrend,
                    borderColor: "#145da0", backgroundColor: "rgba(20,93,160,.15)",
                    fill: true, tension: .3 }] },
            options: { responsive: true, maintainAspectRatio: false,
                scales: { y: { beginAtZero: true } } }
        });
    }

    if (window.readabilityResult && typeof Chart === "undefined") {
        ["easeChartFallback", "gradeChartFallback"].forEach(id => {
            const el = document.getElementById(id);
            if (el) el.hidden = false;
        });
    }

    if (window.readabilityResult && typeof Chart !== "undefined") {
        const result = window.readabilityResult;

        new Chart(document.getElementById("easeChart"), {
            type: "doughnut",
            data: {
                labels: ["Reading Ease", "Remaining"],
                datasets: [{
                    data: [
                        result.ease === null ? 0 : Math.max(0, Math.min(100, result.ease)),
                        result.ease === null ? 100 : Math.max(0, 100 - Math.max(0, Math.min(100, result.ease)))
                    ],
                    backgroundColor: ["#145da0", "#dbe8f2"],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: "bottom" },
                    tooltip: {
                        callbacks: {
                            label: context => result.ease === null ? "Insufficient text" : `${context.label}: ${context.raw}`
                        }
                    }
                },
                cutout: "72%"
            }
        });

        const gradeLabels = ["Flesch-Kincaid", "ARI", "Gunning Fog", "SMOG"];
        const gradeValues = [result.fk, result.ari, result.fog, result.smog];
        new Chart(document.getElementById("gradeChart"), {
            type: "bar",
            data: {
                labels: gradeLabels,
                datasets: [{
                    label: "Estimated grade level",
                    data: gradeValues,
                    backgroundColor: ["#145da0", "#4c91c3", "#76b1d8", "#9bc4df"],
                    borderRadius: 5
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        title: { display: true, text: "US grade level / comparable estimate" }
                    }
                },
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: context => context.raw === null
                                ? "Insufficient text"
                                : `Estimated level: ${context.raw}`
                        }
                    }
                }
            }
        });
    }
});
