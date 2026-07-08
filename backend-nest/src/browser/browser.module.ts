import { Module } from '@nestjs/common';
import { BrowserService } from './browser.service';
import { ConfigService } from '@nestjs/config';

@Module({
  providers: [BrowserService, ConfigService],
  exports: [BrowserService],
})
export class UsersModule {}
