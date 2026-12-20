import { defineConfig, devices } from '@playwright/test'

/*
 * Tests de bout en bout (T12) : mêmes parcours sur Chrome, Edge, Firefox, Safari (WebKit), un téléphone et
 * une tablette. L'API et le site doivent tourner, avec des données fictives neuves (voir README).
 *   npx playwright test                    tous les navigateurs
 *   npx playwright test --project=chrome   un seul
 */
export default defineConfig({
  testDir: './e2e',
  timeout: 30_000,
  workers: 1, // les parcours partagent la même base de données
  reporter: [['list'], ['html', { open: 'never', outputFolder: 'e2e-rapport' }]],
  outputDir: 'e2e-resultats',
  use: {
    baseURL: process.env.E2E_URL ?? 'http://localhost:5173',
    locale: 'fr-FR',
    timezoneId: 'Africa/Casablanca',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  projects: [
    // E2E_CANAL_CHROME=chrome : le Chrome installé sur le poste plutôt que celui téléchargé par Playwright
    { name: 'chrome', use: { ...devices['Desktop Chrome'], channel: process.env.E2E_CANAL_CHROME } },
    { name: 'edge', use: { ...devices['Desktop Edge'] } }, // Edge installé sur le poste (Windows)
    { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
    { name: 'safari', use: { ...devices['Desktop Safari'] } },
    { name: 'telephone', use: { ...devices['Pixel 7'], channel: process.env.E2E_CANAL_CHROME } },
    { name: 'iphone', use: { ...devices['iPhone 14'] } },
    { name: 'tablette', use: { ...devices['iPad (gen 7)'] } },
  ],
})
