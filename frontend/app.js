let mediaRecorder;
let audioChunks = [];

async function recordAndDetectEmotion() {
    const statusDiv = document.getElementById('status');
    const emotionDiv = document.getElementById('emotion');

    statusDiv.textContent = "Status: Recording...";

    // Request mic access
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);
    audioChunks = [];

    mediaRecorder.ondataavailable = e => {
        audioChunks.push(e.data);
    };

    mediaRecorder.onstop = async () => {
        statusDiv.textContent = "Status: Processing...";

        const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
        const formData = new FormData();
        formData.append("file", audioBlob, "recording.webm");

        try {
            const response = await fetch("http://localhost:5050/analyze", {
                method: "POST",
                body: formData
            });

            const data = await response.json();
            emotionDiv.textContent = `Detected Emotion: ${data.emotion} (score: ${data.score})`;
            statusDiv.textContent = "Status: Idle";

        } catch (err) {
            console.error(err);
            statusDiv.textContent = "Status: Error";
        }

        audioChunks = [];
    };

    mediaRecorder.start();

    // Record 30 sec
    setTimeout(() => {
        mediaRecorder.stop();
    }, 30000);
}

// Run automatically every 1 min
setInterval(recordAndDetectEmotion, 60000);