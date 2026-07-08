import { Controller, Get, HttpCode, Res } from '@nestjs/common';
import { HealthService } from './health.service';
import type { Response } from 'express';

@Controller('health')
export class HealthController {
  constructor(private readonly healthService: HealthService) {}

  @Get()
  @HttpCode(200)
  checkStatus(@Res() res: Response) {
    return res.status(200);
  }
}
