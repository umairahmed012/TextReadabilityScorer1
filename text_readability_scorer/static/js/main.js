document.addEventListener("DOMContentLoaded", () => {
    const textInput = document.getElementById("textInput");
    const wordCount = document.getElementById("wordCount");
    const charCount = document.getElementById("charCount");
    const clearButton = document.getElementById("clearButton");
    const sampleButton = document.getElementById("sampleButton");

    const sampleText =
        "Clear writing helps people understand information quickly. " +
        "Use short sentences, familiar words, and specific examples. " +
        "Break complicated ideas into smaller sections. This approach makes professional " +
        "documents easier to read without reducing their meaning.";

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

    if (sampleButton) {
        sampleButton.addEventListener("click", () => {
            textInput.value = sampleText;
            textInput.focus();
            updateCounters();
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
