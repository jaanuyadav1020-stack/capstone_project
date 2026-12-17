import { test as base, expect } from '@playwright/test';
import { AssistantPage } from './pages/assistant-page';

type Fixtures = { assistant: AssistantPage };
export const test = base.extend<Fixtures>({
  assistant: async ({ page }, use) => {
    await use(new AssistantPage(page));
  },
});
export { expect };
