import { expect, type Locator, type Page } from '@playwright/test';

export class AssistantPage {
  readonly question: Locator;
  readonly ask: Locator;
  readonly answer: Locator;
  readonly explanation: Locator;
  readonly citations: Locator;
  constructor(private readonly page: Page) {
    this.question = page.locator('#question');
    this.ask = page.getByRole('button', { name: 'Send' });
    this.answer = page.locator('.assistant-message').last();
    this.explanation = page.locator('.explanation').last();
    this.citations = page.locator('.message-citations li');
  }
  async open(): Promise<void> { await this.page.goto('/'); }
  async askQuestion(question: string): Promise<void> {
    await this.question.fill(question);
    await this.ask.click();
  }
  async expectCitation(documentId: string): Promise<void> {
    const latestCitations = this.page.locator('.assistant-message').last().locator('.message-citations');
    await expect(latestCitations).toContainText(documentId);
  }
}
