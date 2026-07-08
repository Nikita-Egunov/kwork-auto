import { Injectable, OnModuleDestroy, OnModuleInit } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { Browser, chromium } from 'playwright';

@Injectable()
export class BrowserService implements OnModuleInit, OnModuleDestroy {
  private browser: null | Browser = null;
  private initPromise: Promise<void> | null = null;

  constructor(private readonly configService: ConfigService) {}

  onModuleInit() {
    this.initPromise = this.initializeBrowser();
  }

  async onModuleDestroy() {
    await this.closeAllPages();
  }

  private async initializeBrowser() {
    this.browser = await chromium.launch({
      headless: false,
      args: [
        '--no-sandbox',
        '--disable-setuid-sandbox',
        '--disable-dev-shm-usage',
        '--disable-accelerated-2d-canvas',
        '--no-first-run',
        '--no-zygote',
        '--disable-gpu',
      ],
    });
  }

  async getBrowser() {
    if (!this.browser) {
      if (this.initPromise) {
        await this.initPromise;
      } else {
        await this.initializeBrowser();
      }
    }

    return this.browser!;
  }

  async closeAllPages() {
    if (!this.browser) return;

    await this.browser.close();
  }
}
