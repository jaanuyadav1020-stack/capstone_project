import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests/ui',
  fullyParallel: true,
  reporter: [['list'], ['html', { outputFolder: 'playwright-report', open: 'never' }], ['junit', { outputFile: 'artifacts/playwright-junit.xml' }]],
  use: { baseURL: 'http://127.0.0.1:8000', trace: 'retain-on-failure', screenshot: 'only-on-failure', launchOptions: { channel: 'chrome' } },
  webServer: { command: 'python -m bot.server', url: 'http://127.0.0.1:8000/healthz', reuseExistingServer: true, timeout: 30_000 },
});
