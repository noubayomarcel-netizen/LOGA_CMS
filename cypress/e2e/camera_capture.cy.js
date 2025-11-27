/**
 * LOGA CMS - Cypress E2E Test for camera.js
 * Validates start, capture, and stop camera workflow in browser.
 */

describe("Athlete Registration Camera Capture", () => {
  beforeEach(() => {
    // Visit the registration page
    cy.visit("/registration");
  });

  it("starts camera when Start button is clicked", () => {
    cy.get("#startCamBtn").click();
    cy.get("#camVideo").should("be.visible");
  });

  it("captures photo and updates hidden input + preview", () => {
    // Mock canvas toDataURL for deterministic test
    cy.window().then(win => {
      const canvas = win.document.getElementById("camCanvas");
      canvas.toDataURL = () => "data:image/png;base64,TESTDATA";
    });

    cy.get("#startCamBtn").click();
    cy.get("#captureBtn").click();

    cy.get("#photoData").invoke("val").should("contain", "TESTDATA");
    cy.get("#photoPreview img").should("exist");
  });

  it("stops camera and hides video", () => {
    cy.get("#startCamBtn").click();
    cy.get("#stopCamBtn").click();

    cy.get("#camVideo").should("not.be.visible");
    cy.get("#camCanvas").should("not.be.visible");
    cy.get("#photoPreview").should("be.empty");
  });
});
