/*
LOGA CMS - Camera Capture Script (static/js/camera.js)
Handles webcam stream, photo capture, preview, and cleanup.
*/

let stream = null;

// DOM elements
const video = document.getElementById("camVideo");
const canvas = document.getElementById("camCanvas");
const photoData = document.getElementById("photoData");
const preview = document.getElementById("photoPreview");

const startBtn = document.getElementById("startCamBtn");
const captureBtn = document.getElementById("captureBtn");
const stopBtn = document.getElementById("stopCamBtn");

// ============================
// Camera Controls
// ============================
async function startCamera() {
  try {
    // Stop any existing stream
    if (stream) stopCamera();

    stream = await navigator.mediaDevices.getUserMedia({ video: true });
    if (video) {
      video.srcObject = stream;
      await video.play();
      video.style.display = "block";
    }
    if (canvas) canvas.style.display = "none";
    if (preview) preview.innerHTML = "";
  } catch (err) {
    console.error("Camera error:", err);
    alert("Unable to access camera. Please allow permissions.");
  }
}

function stopCamera() {
  if (stream) {
    stream.getTracks().forEach(track => track.stop());
    stream = null;
  }
  if (video) {
    video.srcObject = null;
    video.style.display = "none";
  }
}

// ============================
// Photo Capture
// ============================
function capturePhoto() {
  if (!stream) {
    alert("Camera not started.");
    return;
  }
  if (!canvas || !video) return;

  const ctx = canvas.getContext("2d");
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

  const dataURL = canvas.toDataURL("image/png");
  if (photoData) photoData.value = dataURL;
  if (preview) preview.innerHTML = `<img src="${dataURL}" width="160" style="border-radius:8px">`;

  video.style.display = "none";
  canvas.style.display = "block";
}

// ============================
// Event Wiring
// ============================
if (startBtn) startBtn.addEventListener("click", startCamera);
if (captureBtn) captureBtn.addEventListener("click", capturePhoto);
if (stopBtn) stopBtn.addEventListener("click", stopCamera);
