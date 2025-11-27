/**
 * LOGA CMS - Unit Tests for camera.js
 * Uses Jest + jsdom to simulate DOM and button clicks.
 */

import { jest } from "@jest/globals";

// Mock DOM elements
document.body.innerHTML = `
  <video id="camVideo"></video>
  <canvas id="camCanvas" width="320" height="240"></canvas>
  <input type="hidden" id="photoData">
  <div id="photoPreview"></div>
  <button id="startCamBtn"></button>
  <button id="captureBtn"></button>
  <button id="stopCamBtn"></button>
`;

// Mock canvas context
const canvas = document.getElementById("camCanvas");
canvas.getContext = jest.fn(() => ({
  drawImage: jest.fn(),
  clearRect: jest.fn()
}));

// Mock getUserMedia
global.navigator.mediaDevices = {
  getUserMedia: jest.fn(() =>
    Promise.resolve({
      getTracks: () => [{ stop: jest.fn() }]
    })
  )
};

// Import script AFTER mocks
import "../static/js/camera.js";

describe("camera.js", () => {
  test("startCamera sets video srcObject and shows video", async () => {
    const startBtn = document.getElementById("startCamBtn");
    startBtn.click();
    await Promise.resolve(); // wait for async

    const video = document.getElementById("camVideo");
    expect(video.style.display).toBe("block");
    expect(video.srcObject).toBeTruthy();
  });

  test("capturePhoto updates hidden input and preview", () => {
    const captureBtn = document.getElementById("captureBtn");
    const photoData = document.getElementById("photoData");
    const preview = document.getElementById("photoPreview");

    // Mock canvas toDataURL
    canvas.toDataURL = jest.fn(() => "data:image/png;base64,TESTDATA");

    captureBtn.click();

    expect(photoData.value).toContain("TESTDATA");
    expect(preview.innerHTML).toContain("img");
  });

  test("stopCamera clears video srcObject and hides video", () => {
    const stopBtn = document.getElementById("stopCamBtn");
    const video = document.getElementById("camVideo");

    stopBtn.click();

    expect(video.srcObject).toBeNull();
    expect(video.style.display).toBe("none");
  });
});
