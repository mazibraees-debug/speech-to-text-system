let mediaRecorder;
let audioChunks = [];

const recordBtn = document.getElementById('recordBtn');
const stopBtn = document.getElementById('stopBtn');
const uploadBtn = document.getElementById('uploadBtn');
const audioFileInput = document.getElementById('audioFile');
const resultDiv = document.getElementById('result');
const status = document.getElementById('status');

recordBtn.addEventListener('click', async () => {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];

        mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
        mediaRecorder.onstop = async () => {
            const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
            const formData = new FormData();
            formData.append('file', audioBlob, 'recording.webm');

            status.textContent = "Transcribing...";
            resultDiv.textContent = "Processing...";

            try {
                const response = await fetch('/transcribe', { method: 'POST', body: formData });
                const data = await response.json();
                if (data.error) resultDiv.textContent = `Error: ${data.error}`;
                else resultDiv.textContent = data.text;
            } catch (err) {
                resultDiv.textContent = `Failed: ${err.message}`;
            } finally {
                status.textContent = "";
            }
        };

        mediaRecorder.start();
        recordBtn.disabled = true;
        stopBtn.disabled = false;
        status.textContent = "Recording... Speak now!";
    } catch (err) {
        alert("Microphone access denied or not available.");
    }
});

stopBtn.addEventListener('click', () => {
    mediaRecorder.stop();
    recordBtn.disabled = false;
    stopBtn.disabled = true;
    status.textContent = "Recording stopped. Transcribing...";
});

uploadBtn.addEventListener('click', async () => {
    const file = audioFileInput.files[0];
    if (!file) { alert("Please select an audio file!"); return; }

    const formData = new FormData();
    formData.append('file', file);

    status.textContent = "Transcribing...";
    resultDiv.textContent = "Processing...";

    try {
        const response = await fetch('/transcribe', { method: 'POST', body: formData });
        const data = await response.json();
        if (data.error) resultDiv.textContent = `Error: ${data.error}`;
        else resultDiv.textContent = data.text;
    } catch (err) {
        resultDiv.textContent = `Failed: ${err.message}`;
    } finally {
        status.textContent = "";
    }
});